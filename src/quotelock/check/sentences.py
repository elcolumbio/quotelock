"""Minimal sentence splitter (stdlib). Good enough for DE/EN prose checks."""

from __future__ import annotations

import re


_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ]|§|\d)")


def split_sentences(text: str) -> list[str]:
    text = text.strip()
    if not text:
        return []
    parts = _SPLIT.split(text)
    return [p.strip() for p in parts if p.strip()]


def extract_anchors(sentence: str) -> list[str]:
    """Pull checkable anchors: figures, § citations, defined Euro amounts, Art."""
    anchors: list[str] = []
    # Euro / currency figures
    for m in re.finditer(
        r"\b\d{1,3}(?:[.\s]\d{3})*(?:,\d+)?\s*Euro\b|\b\d+\s*€|\b€\s*\d+",
        sentence,
    ):
        anchors.append(m.group(0))
    # bare significant numbers that look like amounts
    for m in re.finditer(r"\b\d{2,4}\b", sentence):
        anchors.append(m.group(0))
    # legal citations
    for m in re.finditer(
        r"§\s*\d+[a-z]?(?:\s*Abs(?:atz)?\.?\s*\d+)?|"
        r"Art(?:ikel)?\.?\s*\d+[a-z]?",
        sentence,
        re.IGNORECASE,
    ):
        anchors.append(m.group(0))
    # distinctive terms
    for m in re.finditer(
        r"\b(?:Pflegegrad\s*\d|Würde des Menschen|Grundrechte|Bundesstaat)\b",
        sentence,
    ):
        anchors.append(m.group(0))
    # dedupe preserving order
    seen: set[str] = set()
    out: list[str] = []
    for a in anchors:
        if a not in seen:
            seen.add(a)
            out.append(a)
    return out
