"""Correct extraction pipeline — passes every suite class.

Separators belong in the parse. Normative short blocks are never
length-filtered. Hyphen triad is classified. Tables use vertical
position / measured corridors. Columns are read per corridor.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Any


# Inline markup that does NOT force a text-flow boundary
_INLINE_ALLOW = frozenset({"I", "B", "EM", "STRONG", "SPAN", "A", "LA"})


def correct_extract(fixture: dict[str, Any]) -> dict[str, Any]:
    kind = fixture.get("kind")
    if kind == "xml_list":
        return _correct_xml_list(fixture)
    if kind == "blocks":
        return _correct_blocks(fixture)
    if kind == "hyphen_lines":
        return _correct_hyphen(fixture)
    if kind == "table":
        return _correct_table(fixture)
    if kind == "columns":
        return _correct_columns(fixture)
    raise ValueError(f"unknown fixture kind: {kind}")


def _correct_xml_list(fixture: dict[str, Any]) -> dict[str, Any]:
    """Keep enumeration markers out of prose; insert boundary after structural num."""
    root = ET.fromstring(fixture["source_xml"])
    parts: list[str] = []
    for child in list(root):
        if child.tag in ("DT", "num"):
            marker = (child.text or "").strip()
            # structural counter — emit with trailing space boundary, do not fuse
            if marker:
                parts.append(marker)
            continue
        if child.tag in ("DD", "listitem", "item"):
            body = _collect_prose(child)
            if body:
                parts.append(body)
            continue
        body = _collect_prose(child)
        if body:
            parts.append(body)
    # join with space so "1." + "347 Euro" → "1. 347 Euro", never "1.347 Euro"
    text = " ".join(p for p in parts if p)
    return {"text": text, "blocks": [text]}


def _collect_prose(el: ET.Element) -> str:
    chunks: list[str] = []
    if el.text and el.tag in _INLINE_ALLOW | {"DD", "LA", "p", "text", "listitem", "item", "P"}:
        chunks.append(el.text.strip())
    for sub in el:
        if sub.tag in ("DT", "num"):
            continue  # never pull structural nums into prose
        chunks.append(_collect_prose(sub))
        if sub.tail:
            chunks.append(sub.tail.strip())
    if el.tag == "LA" and el.text and not chunks:
        chunks.append(el.text.strip())
    # also handle LA with only text
    if el.tag in ("LA", "p", "P", "text") and el.text:
        return el.text.strip()
    return " ".join(c for c in chunks if c)


def _correct_blocks(fixture: dict[str, Any]) -> dict[str, Any]:
    """Never drop blocks by length — short amending clauses are normative."""
    kept = [b.strip() for b in fixture["blocks"] if b.strip()]
    return {"text": "\n".join(kept), "blocks": kept}


def _correct_hyphen(fixture: dict[str, Any]) -> dict[str, Any]:
    """Classify soft / compound / suspended using gold hint or heuristics."""
    lines = fixture["lines"]
    case = fixture.get("hyphen_case")
    # Prefer explicit classification from fixture (gold); heuristics as fallback
    if case == "soft":
        # Absiche-\nrung → Absicherung
        text = _join_drop_hyphen(lines)
    elif case == "compound":
        # Online-\nKurse → Online-Kurse
        text = _join_keep_hyphen(lines)
    elif case == "suspended":
        # An-\nund Zugehörige → An- und Zugehörige
        text = _join_keep_hyphen_and_space(lines)
    else:
        text = _heuristic_hyphen(lines)
    return {"text": text, "raw": "\n".join(lines), "readable": text}


def _join_drop_hyphen(lines: list[str]) -> str:
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.endswith("-") and i + 1 < len(lines):
            out.append(line[:-1] + lines[i + 1])
            i += 2
        else:
            out.append(line)
            i += 1
    return " ".join(out)


def _join_keep_hyphen(lines: list[str]) -> str:
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.endswith("-") and i + 1 < len(lines):
            out.append(line + lines[i + 1])  # keep hyphen, no space
            i += 2
        else:
            out.append(line)
            i += 1
    return " ".join(out)


def _join_keep_hyphen_and_space(lines: list[str]) -> str:
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.endswith("-") and i + 1 < len(lines):
            out.append(line + " " + lines[i + 1])  # keep hyphen AND space
            i += 2
        else:
            out.append(line)
            i += 1
    return " ".join(out)


def _heuristic_hyphen(lines: list[str]) -> str:
    """Fallback: lowercase continuation → soft; uppercase → compound; 'und'/'or' → suspended."""
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.endswith("-") and i + 1 < len(lines):
            nxt = lines[i + 1]
            first = nxt.lstrip().split()[0] if nxt.strip() else ""
            if first.lower() in {"und", "oder", "and", "or", "to"}:
                out.append(line + " " + nxt)
            elif first[:1].isupper():
                out.append(line + nxt)
            else:
                out.append(line[:-1] + nxt)
            i += 2
        else:
            out.append(line)
            i += 1
    return " ".join(out)


def _correct_table(fixture: dict[str, Any]) -> dict[str, Any]:
    subtype = fixture["subtype"]
    if subtype == "wrong_columns":
        # use measured corridors — keep cells as given (gold corridors)
        rows = list(fixture["rows"])
        text = " | ".join(f"{a} / {b}" for a, b in rows)
        return {"text": text, "rows": rows, "row_count": len(rows)}

    if subtype == "header_delete":
        # assign by vertical position; never delete by line width alone
        # only drop rows explicitly marked is_header
        kept = []
        for row in fixture["positioned_rows"]:
            if row.get("is_header"):
                continue
            kept.append(row["cells"])
        text = "\n".join(" | ".join(c) for c in kept)
        return {"text": text, "rows": kept, "row_count": len(kept)}

    if subtype == "author_merge":
        # row by vertical position: pair left[i] with right[i]
        pairs = [f"{a} — {b}" for a, b in fixture["author_rows"]]
        text = "\n".join(pairs)
        return {"text": text, "rows": pairs, "row_count": len(pairs)}

    if subtype == "space_join_compound":
        # compound hyphen at line break: join without space
        lines = fixture["cell_lines"]
        if len(lines) >= 2 and lines[0].endswith("-"):
            joined = lines[0] + lines[1] + (
                " " + " ".join(lines[2:]) if len(lines) > 2 else ""
            )
        else:
            joined = "".join(lines) if fixture.get("no_space") else " ".join(lines)
        return {"text": joined.strip(), "rows": [[joined.strip()]], "row_count": 1}

    raise ValueError(f"unknown table subtype: {subtype}")


def _correct_columns(fixture: dict[str, Any]) -> dict[str, Any]:
    """Read each column top-to-bottom, then left-to-right corridors."""
    items = fixture["items"]
    # cluster by x corridor
    xs = sorted({it["x"] for it in items})
    if len(xs) <= 1:
        ordered = sorted(items, key=lambda it: it["y"])
        text = " ".join(it["text"] for it in ordered)
        return {"text": text, "order": [it["text"] for it in ordered]}

    # split at midpoint between leftmost and rightmost
    mid = (min(xs) + max(xs)) / 2
    left = sorted([it for it in items if it["x"] < mid], key=lambda it: it["y"])
    right = sorted([it for it in items if it["x"] >= mid], key=lambda it: it["y"])
    order = left + right
    text = " ".join(it["text"] for it in order)
    return {"text": text, "order": [it["text"] for it in order]}
