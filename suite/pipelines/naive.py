"""Naive extraction pipeline — intentionally fails every suite class.

Mirrors real silent failures: concatenate list markers into numbers,
drop short blocks, wrong hyphen joins, space-join table lines,
interleave columns in document order.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Any


def naive_extract(fixture: dict[str, Any]) -> dict[str, Any]:
    """Extract text from a fixture the naive (corrupting) way."""
    kind = fixture.get("kind")
    if kind == "xml_list":
        return _naive_xml_list(fixture)
    if kind == "blocks":
        return _naive_blocks(fixture)
    if kind == "hyphen_lines":
        return _naive_hyphen(fixture)
    if kind == "table":
        return _naive_table(fixture)
    if kind == "columns":
        return _naive_columns(fixture)
    raise ValueError(f"unknown fixture kind: {kind}")


def _naive_xml_list(fixture: dict[str, Any]) -> dict[str, Any]:
    """Fuse <DT> marker into following <LA> text (no boundary)."""
    root = ET.fromstring(fixture["source_xml"])
    parts: list[str] = []
    for el in root.iter():
        if el.tag in ("DT", "num"):
            parts.append((el.text or "").strip())
        elif el.tag in ("LA", "p", "DD"):
            # take direct text and nested LA
            text = "".join(el.itertext()).strip()
            if text:
                parts.append(text)
        elif el.tag == "text" and el.text:
            parts.append(el.text.strip())
    # naive: join with empty string between marker and body → "1."+"347" = "1.347"
    fused = "".join(parts) if fixture.get("join_empty", True) else " ".join(parts)
    # also produce a space-joined variant for some cases
    if not fixture.get("join_empty", True):
        fused = "".join(parts)
    return {"text": fused, "blocks": [fused]}


def _naive_blocks(fixture: dict[str, Any]) -> dict[str, Any]:
    """Drop blocks shorter than min_length (default 60)."""
    min_len = fixture.get("min_length", 60)
    kept = []
    for block in fixture["blocks"]:
        if len(block.strip()) >= min_len:
            kept.append(block.strip())
    return {"text": "\n".join(kept), "blocks": kept}


def _naive_hyphen(fixture: dict[str, Any]) -> dict[str, Any]:
    """Apply the common wrong rule for each hyphen case.

    Soft: keep hyphen (Absiche-rung). Compound: drop hyphen (OnlineKurse).
    Suspended: drop hyphen (Anund). One pipeline, case-typical bugs.
    """
    lines = fixture["lines"]
    case = fixture.get("hyphen_case")
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.endswith("-") and i + 1 < len(lines):
            nxt = lines[i + 1]
            if case == "soft":
                out.append(line + nxt)  # keep hyphen — wrong for soft
            elif case == "compound":
                out.append(line[:-1] + nxt)  # drop hyphen — wrong for compound
            elif case == "suspended":
                out.append(line[:-1] + nxt)  # drop hyphen — wrong for suspended
            else:
                out.append(line[:-1] + nxt)
            i += 2
        else:
            out.append(line)
            i += 1
    return {"text": " ".join(out), "raw": "\n".join(lines)}


def _naive_table(fixture: dict[str, Any]) -> dict[str, Any]:
    """Corrupt tables depending on subtype."""
    subtype = fixture["subtype"]
    if subtype == "wrong_columns":
        # guess mid gutter — migrate last token of left into right
        rows = []
        for left, right in fixture["rows"]:
            left_toks = left.split()
            if left_toks:
                migrated = left_toks[-1]
                rows.append((" ".join(left_toks[:-1]), migrated + " " + right))
            else:
                rows.append((left, right))
        text = " | ".join(f"{a} / {b}" for a, b in rows)
        return {"text": text, "rows": rows, "row_count": len(rows)}

    if subtype == "header_delete":
        # delete rows whose line width matches "header" heuristic
        header_width = fixture.get("header_width", 40)
        kept = []
        for row in fixture["positioned_rows"]:
            line = " ".join(row["cells"])
            if len(line) == header_width:
                continue  # wrongly treat as header
            kept.append(row["cells"])
        text = "\n".join(" | ".join(c) for c in kept)
        return {"text": text, "rows": kept, "row_count": len(kept)}

    if subtype == "author_merge":
        # emit columns sequentially (all left then all right) → merge authors
        left = [r[0] for r in fixture["author_rows"]]
        right = [r[1] for r in fixture["author_rows"]]
        merged = " ".join(left + right)
        return {"text": merged, "rows": [merged], "row_count": 1}

    if subtype == "space_join_compound":
        # join soft-broken compound cell with space after hyphen
        lines = fixture["cell_lines"]
        joined = " ".join(lines)  # "Online-" + " " + "Pflegekurs"
        return {"text": joined, "rows": [[joined]], "row_count": 1}

    raise ValueError(f"unknown table subtype: {subtype}")


def _naive_columns(fixture: dict[str, Any]) -> dict[str, Any]:
    """Interleave by y-order across columns (document order without column awareness)."""
    items = sorted(fixture["items"], key=lambda it: (it["y"], it["x"]))
    text = " ".join(it["text"] for it in items)
    return {"text": text, "order": [it["text"] for it in items]}
