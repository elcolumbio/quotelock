"""SQLite corpus store. Build artefact; coordinate + fingerprint, not row ids."""

from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path
from typing import Any, Iterable

from quotelock.ranks import require_rank


SCHEMA = """
PRAGMA busy_timeout=30000;

CREATE TABLE IF NOT EXISTS documents (
    doc_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    source_path TEXT NOT NULL,
    source_url TEXT,
    stand TEXT,
    rank_code TEXT NOT NULL,
    rank_label TEXT NOT NULL,
    rank_numeric INTEGER,  -- NULL for draft (non-numeric)
    rank_binds TEXT NOT NULL,
    fingerprint TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS passages (
    -- stable identity is (coordinate, text_fingerprint), NOT rowid
    coordinate TEXT NOT NULL,
    doc_id TEXT NOT NULL REFERENCES documents(doc_id),
    text TEXT NOT NULL,
    text_fingerprint TEXT NOT NULL,
    link TEXT,
    PRIMARY KEY (coordinate, text_fingerprint)
);

CREATE INDEX IF NOT EXISTS idx_passages_doc ON passages(doc_id);
CREATE INDEX IF NOT EXISTS idx_passages_fp ON passages(text_fingerprint);
"""


def text_fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def connect(path: Path | str) -> sqlite3.Connection:
    """Create or update a store. Readers should use open_corpus instead."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=30000")
    conn.executescript(SCHEMA)
    return conn


def _require_content(conn: sqlite3.Connection) -> None:
    row = conn.execute(
        "SELECT 1 FROM passages JOIN documents USING (doc_id) LIMIT 1"
    ).fetchone()
    if row is None:
        raise sqlite3.DatabaseError("empty corpus: no searchable passages")


def open_corpus(path: Path | str) -> sqlite3.Connection:
    """Open an existing corpus read-only. Never create an empty store on a miss."""
    uri = Path(path).resolve().as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=30)
    conn.row_factory = sqlite3.Row
    try:
        _require_content(conn)
        for doc in conn.execute(
            "SELECT doc_id, rank_code, rank_label, rank_numeric, rank_binds, "
            "EXISTS (SELECT 1 FROM passages p WHERE p.doc_id = d.doc_id) AS populated "
            "FROM documents d"
        ):
            if not doc["populated"]:
                raise sqlite3.DatabaseError(f"no passages for {doc['doc_id']}")
            try:
                rank = require_rank(doc["rank_code"])
            except ValueError as exc:
                raise sqlite3.DatabaseError(str(exc)) from exc
            if (doc["rank_label"], doc["rank_numeric"], doc["rank_binds"]) != (
                rank.label, rank.numeric, rank.binds
            ):
                raise sqlite3.DatabaseError(f"inconsistent rank for {doc['doc_id']}")
    except sqlite3.Error:
        conn.close()
        raise
    return conn


def upsert_document(conn: sqlite3.Connection, doc: dict[str, Any]) -> None:
    rank = require_rank(doc.get("rank_code"))
    existing = conn.execute(
        "SELECT rank_code FROM documents WHERE doc_id = ?", (doc["doc_id"],)
    ).fetchone()
    if existing is not None and existing[0] != rank.code:
        raise ValueError(f"cannot change the rank of {doc['doc_id']}")
    conn.execute(
        """
        INSERT INTO documents (
            doc_id, title, source_path, source_url, stand,
            rank_code, rank_label, rank_numeric, rank_binds, fingerprint
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(doc_id) DO UPDATE SET
            title=excluded.title,
            source_path=excluded.source_path,
            source_url=excluded.source_url,
            stand=excluded.stand,
            fingerprint=excluded.fingerprint
        """,
        (
            doc["doc_id"],
            doc["title"],
            doc["source_path"],
            doc.get("source_url"),
            doc.get("stand"),
            rank.code,
            rank.label,
            rank.numeric,
            rank.binds,
            doc["fingerprint"],
        ),
    )


def upsert_passage(conn: sqlite3.Connection, passage: dict[str, Any]) -> None:
    fp = passage.get("text_fingerprint") or text_fingerprint(passage["text"])
    conn.execute(
        """
        INSERT INTO passages (coordinate, doc_id, text, text_fingerprint, link)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(coordinate, text_fingerprint) DO UPDATE SET
            text=excluded.text,
            link=excluded.link,
            doc_id=excluded.doc_id
        """,
        (
            passage["coordinate"],
            passage["doc_id"],
            passage["text"],
            fp,
            passage.get("link"),
        ),
    )


def count_documents(conn: sqlite3.Connection) -> int:
    return int(conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0])


def count_passages(conn: sqlite3.Connection) -> int:
    return int(conn.execute("SELECT COUNT(*) FROM passages").fetchone()[0])


def lookup_by_anchors(
    conn: sqlite3.Connection, anchors: Iterable[str], limit: int = 20
) -> list[dict[str, Any]]:
    """Find up to limit passages containing all literal anchors."""
    _require_content(conn)
    anchors = [a for a in anchors if a]
    if not anchors or limit <= 0:
        return []
    # Stream all first-anchor candidates. Only complete literal matches spend the limit.
    rows = conn.execute(
        """
        SELECT p.coordinate, p.doc_id, p.text, p.text_fingerprint, p.link,
               d.title, d.rank_code, d.rank_label, d.rank_numeric, d.rank_binds,
               d.source_url, d.stand
        FROM passages p
        JOIN documents d ON d.doc_id = p.doc_id
        WHERE instr(p.text, ?) > 0
        ORDER BY p.coordinate, p.text_fingerprint
        """,
        (anchors[0],),
    )
    remaining = anchors[1:]
    out = []
    for row in rows:
        text = row["text"]
        if all(a in text for a in remaining):
            out.append(dict(row))
            if len(out) >= limit:
                break
    return out


def get_passage_by_coordinate(
    conn: sqlite3.Connection, coordinate: str, fingerprint: str
) -> dict[str, Any] | None:
    row = conn.execute(
        """
        SELECT p.*, d.rank_code, d.rank_label, d.rank_numeric, d.rank_binds, d.title
        FROM passages p
        JOIN documents d ON d.doc_id = p.doc_id
        WHERE p.coordinate = ? AND p.text_fingerprint = ?
        """,
        (coordinate, fingerprint),
    ).fetchone()
    return dict(row) if row else None


def passages_for_doc(conn: sqlite3.Connection, doc_id: str) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT * FROM passages WHERE doc_id = ? ORDER BY coordinate",
        (doc_id,),
    ).fetchall()
    return [dict(r) for r in rows]
