"""SQLite corpus store. Build artefact; coordinate + fingerprint, not row ids."""

from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path
from typing import Any, Iterable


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
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=30000")
    conn.executescript(SCHEMA)
    return conn


def upsert_document(conn: sqlite3.Connection, doc: dict[str, Any]) -> None:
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
            rank_code=excluded.rank_code,
            rank_label=excluded.rank_label,
            rank_numeric=excluded.rank_numeric,
            rank_binds=excluded.rank_binds,
            fingerprint=excluded.fingerprint
        """,
        (
            doc["doc_id"],
            doc["title"],
            doc["source_path"],
            doc.get("source_url"),
            doc.get("stand"),
            doc["rank_code"],
            doc["rank_label"],
            doc.get("rank_numeric"),
            doc["rank_binds"],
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
    """Deterministic lexical lookup: passage must contain each anchor as substring."""
    anchors = [a for a in anchors if a]
    if not anchors:
        return []
    # Start from first anchor, filter in Python for remaining (small corpora)
    like = f"%{anchors[0]}%"
    rows = conn.execute(
        """
        SELECT p.coordinate, p.doc_id, p.text, p.text_fingerprint, p.link,
               d.title, d.rank_code, d.rank_label, d.rank_numeric, d.rank_binds,
               d.source_url, d.stand
        FROM passages p
        JOIN documents d ON d.doc_id = p.doc_id
        WHERE p.text LIKE ?
        LIMIT ?
        """,
        (like, limit * 5),
    ).fetchall()
    out = []
    for row in rows:
        text = row["text"]
        if all(a in text for a in anchors[1:]):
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
