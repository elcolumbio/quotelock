"""Freshness check — fingerprint mirrors against sources/; exit 1 on move."""

from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from quotelock.corpus import db


def check_freshness(db_path: Path, sources: Path) -> int:
    try:
        with closing(db.open_corpus(db_path)) as conn:
            rows = conn.execute(
                "SELECT doc_id, source_path, fingerprint, title FROM documents"
            ).fetchall()
    except (OSError, sqlite3.Error) as exc:
        print(
            f"ERROR: could not look in corpus store at {db_path}: {exc}",
            file=sys.stderr,
        )
        return 2

    moved: list[str] = []
    sources = sources.resolve()
    for row in rows:
        # Older builds used absolute paths. Never substitute a different file of the same name.
        path = (sources / row["source_path"]).resolve()
        if not path.is_relative_to(sources) or not path.is_file():
            moved.append(f"{row['doc_id']}: source file missing ({row['source_path']})")
            continue
        raw = path.read_bytes()
        fp = hashlib.sha256(raw).hexdigest()[:16]
        if fp != row["fingerprint"]:
            moved.append(
                f"{row['doc_id']} ({row['title']}): fingerprint {row['fingerprint']} → {fp}"
            )

    report_path = Path("data/freshness.json")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps({"moved": moved, "checked": len(rows)}, indent=2) + "\n",
        encoding="utf-8",
    )

    if moved:
        print("source(s) moved — findings resting on them need recheck:")
        for m in moved:
            print(f"  - {m}")
        print(f"wrote {report_path}")
        return 1

    print(f"all {len(rows)} documents match sources/ fingerprints")
    print(f"wrote {report_path}")
    return 0
