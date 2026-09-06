"""Build corpus DB from sources/ with no network access."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from quotelock.corpus import db
from quotelock.corpus.gii import parse_gii_xml
from quotelock.ranks import require_rank


# Abort if corpus is implausibly small (half-corpus looks like a working tool)
MIN_DOCUMENTS = 1
MIN_PASSAGES = 3


def default_paths(root: Path | None = None) -> tuple[Path, Path]:
    root = root or Path.cwd()
    return root / "sources", root / "data" / "corpus.db"


def load_manifest(sources: Path) -> list[dict]:
    manifest = sources / "manifest.json"
    if manifest.exists():
        return json.loads(manifest.read_text(encoding="utf-8"))
    # discover XML under sources/gii/
    entries = []
    gii = sources / "gii"
    if gii.is_dir():
        for path in sorted(gii.rglob("*.xml")):
            entries.append(
                {
                    "path": str(path.relative_to(sources)),
                    "adapter": "gii",
                    "rank": "binding_law",
                }
            )
    return entries


def build_corpus(
    sources: Path,
    db_path: Path,
    *,
    min_documents: int = MIN_DOCUMENTS,
    min_passages: int = MIN_PASSAGES,
) -> dict:
    """Build SQLite corpus from sources/. Raises SystemExit on truncated corpus."""
    if not sources.is_dir():
        raise SystemExit(f"sources/ missing: {sources}")

    entries = load_manifest(sources)
    if not entries:
        raise SystemExit(
            f"no sources found under {sources}; refuse to build empty corpus"
        )

    if db_path.exists():
        db_path.unlink()
    conn = db.connect(db_path)

    n_docs = 0
    n_passages = 0
    ranks_seen: dict[str, int] = {}

    for entry in entries:
        rel = entry["path"]
        path = sources / rel
        if not path.exists():
            raise SystemExit(f"manifest entry missing on disk: {path}")
        adapter = entry.get("adapter", "gii")
        rank_code = entry.get("rank", "binding_law")
        require_rank(rank_code)  # refuse ingest without valid rank

        if adapter != "gii":
            raise SystemExit(f"unknown adapter {adapter!r}")

        parsed = parse_gii_xml(
            path, rank_code=rank_code, doc_id=entry.get("doc_id")
        )
        db.upsert_document(conn, parsed["document"])
        for passage in parsed["passages"]:
            db.upsert_passage(conn, passage)
            n_passages += 1
        n_docs += 1
        ranks_seen[rank_code] = ranks_seen.get(rank_code, 0) + 1

    conn.commit()

    if n_docs < min_documents or n_passages < min_passages:
        conn.close()
        if db_path.exists():
            db_path.unlink()
        raise SystemExit(
            f"corpus implausibly small: {n_docs} documents, {n_passages} passages "
            f"(min {min_documents}/{min_passages}); aborting. "
            "A half-built corpus answers 'not covered' while looking healthy."
        )

    stats = {
        "documents": n_docs,
        "passages": n_passages,
        "ranks": ranks_seen,
        "db": str(db_path),
    }
    conn.close()
    return stats


def main(argv: list[str] | None = None) -> int:
    root = Path.cwd()
    sources, db_path = default_paths(root)
    print("quotelock corpus build — citation checker, not an approval")
    stats = build_corpus(sources, db_path)
    print(
        f"built {stats['documents']} documents / {stats['passages']} passages → {stats['db']}"
    )
    print(f"rank distribution: {stats['ranks']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
