"""Findings as committed NDJSON — coordinate + fingerprint, not row ids."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterator

from quotelock.corpus import db


def write_ndjson(path: Path, findings: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for f in findings:
            # Only store statements that have evidence (gap beats unsupported)
            if f.get("outcome") in {"passage_match", "passage_confirmed"}:
                if not f.get("passages") and not f.get("quotation"):
                    continue
            fh.write(json.dumps(f, ensure_ascii=False) + "\n")


def read_ndjson(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(
            f"findings store unreachable: {path} "
            "(cannot look — distinct from nothing found)"
        )
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def reload_finding(
    conn,
    finding: dict[str, Any],
) -> dict[str, Any] | None:
    """Resolve by coordinate + fingerprint.

    | passage gone              | evidence drops; return None (not loaded)
    | present, text changed     | keep, mark recheck
    | present, fingerprint ok   | keep
    """
    q = finding.get("quotation") or {}
    if not q and finding.get("passages"):
        # take first passage as the bound evidence
        p0 = finding["passages"][0]
        q = {
            "coordinate": p0["coordinate"],
            "text_fingerprint": p0["text_fingerprint"],
            "text": p0.get("text"),
            "link": p0.get("link"),
        }
    coord = q.get("coordinate")
    fp = q.get("text_fingerprint")
    if not coord or not fp:
        return None

    row = db.get_passage_by_coordinate(conn, coord, fp)
    if row is None:
        # same coordinate, different text?
        rows = conn.execute(
            "SELECT * FROM passages WHERE coordinate = ?", (coord,)
        ).fetchall()
        if not rows:
            return None  # passage gone — do not load
        # present but fingerprint mismatch → recheck
        updated = dict(finding)
        updated["status"] = "recheck"
        updated["recheck_reason"] = (
            f"passage at {coord} present but text fingerprint moved "
            f"(was {fp})"
        )
        updated["quotation"] = {
            "coordinate": coord,
            "text": rows[0]["text"],
            "text_fingerprint": rows[0]["text_fingerprint"],
            "link": rows[0]["link"],
        }
        return updated

    updated = dict(finding)
    updated["status"] = "ok"
    return updated
