"""Freshness check — fingerprint mirrors against sources/; exit 1 on move."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from quotelock.corpus import db


def check_freshness(db_path: Path, sources: Path) -> int:
    if not db_path.exists():
        print(
            f"ERROR: corpus store unreachable at {db_path} (could not look)",
            file=sys.stderr,
        )
        return 2

    conn = db.connect(db_path)
    moved: list[str] = []
    rows = conn.execute(
        "SELECT doc_id, source_path, fingerprint, title FROM documents"
    ).fetchall()

    for row in rows:
        # source_path may be absolute from build time
        path = Path(row["source_path"])
        if not path.exists():
            # try relative to sources/
            rel = path.name
            cand = list(sources.rglob(rel))
            if cand:
                path = cand[0]
            else:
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
        conn.close()
        return 1

    print(f"all {len(rows)} documents match sources/ fingerprints")
    print(f"wrote {report_path}")
    conn.close()
    return 0
