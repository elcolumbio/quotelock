"""Build corpus DB from sources/ with no network access."""

from __future__ import annotations

import json
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree.ElementTree import ParseError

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
    if not manifest.is_file() or not manifest.resolve().is_relative_to(sources.resolve()):
        raise SystemExit(f"missing {manifest}: every document needs an explicit rank")
    entries = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(entries, list) or not entries:
        raise SystemExit(f"{manifest} must list at least one source")
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            raise ValueError(f"invalid source entry in {manifest}")
        if not isinstance(entry.get("rank"), str) or not entry["rank"]:
            raise ValueError(f"{entry['path']} needs an explicit rank")
        require_rank(entry["rank"])
    return entries


def build_corpus(
    sources: Path,
    db_path: Path,
    *,
    min_documents: int = MIN_DOCUMENTS,
    min_passages: int = MIN_PASSAGES,
) -> dict:
    """Build and validate a sibling database, then publish it in one rename."""
    sources = sources.resolve()
    if not sources.is_dir():
        raise SystemExit(f"sources/ missing: {sources}")

    entries = load_manifest(sources)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    ranks_seen: dict[str, int] = {}
    seen: set[str] = set()

    with TemporaryDirectory(dir=db_path.parent, prefix=".corpus-") as tmp:
        pending = Path(tmp) / "corpus.db"
        with closing(db.connect(pending)) as conn:
            for entry in entries:
                rel = Path(entry["path"])
                path = (sources / rel).resolve()
                if rel.is_absolute() or not path.is_relative_to(sources):
                    raise ValueError(f"expected a path under sources/: {rel}")
                if not path.is_file():
                    raise SystemExit(f"manifest entry missing on disk: {path}")
                if entry.get("adapter", "gii") != "gii":
                    raise SystemExit(f"unknown adapter {entry['adapter']!r}")

                rank = entry["rank"]
                try:
                    parsed = parse_gii_xml(path, rank_code=rank, doc_id=entry.get("doc_id"))
                except ParseError as exc:
                    raise ValueError(f"invalid XML in {rel}: {exc}") from exc
                doc = parsed["document"]
                if doc["doc_id"] in seen:
                    raise ValueError(f"duplicate document id: {doc['doc_id']}")
                if not parsed["passages"]:
                    raise SystemExit(f"corpus implausibly small: no passages in {rel}")
                seen.add(doc["doc_id"])
                doc["source_path"] = str(rel)
                db.upsert_document(conn, doc)
                for passage in parsed["passages"]:
                    db.upsert_passage(conn, passage)
                ranks_seen[rank] = ranks_seen.get(rank, 0) + 1

            conn.commit()
        # Check the committed store as a reader. Upserts may collapse repeated passages.
        with closing(db.open_corpus(pending)) as checked:
            n_docs = db.count_documents(checked)
            n_passages = db.count_passages(checked)
            if n_docs < min_documents or n_passages < min_passages:
                raise SystemExit(
                    f"corpus implausibly small: {n_docs} documents, {n_passages} passages "
                    f"(min {min_documents}/{min_passages}); aborting."
                )
        pending.replace(db_path)

    return {
        "documents": n_docs,
        "passages": n_passages,
        "ranks": ranks_seen,
        "db": str(db_path),
    }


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
