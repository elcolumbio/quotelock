"""Stage 1 — deterministic anchor lookup. Never says 'covered'.

Returns matching passages or nothing in the corpus.
"""

from __future__ import annotations

import sqlite3
from typing import Any

from quotelock.check.sentences import extract_anchors, split_sentences
from quotelock.corpus import db


MAX_CANDIDATES = 20


OUTCOME_PASSAGE = "passage_match"
OUTCOME_NOTHING = "nothing_in_corpus"
OUTCOME_DERIVED = "derived_arithmetic"


def is_derived_arithmetic(sentence: str) -> bool:
    """Heuristic: sentence asserts a product/sum not expected as a literal passage."""
    s = sentence.lower()
    if "×" in sentence or " x " in s or "pro jahr" in s or "per year" in s:
        if any(ch.isdigit() for ch in sentence) and ("=" in sentence or "ergibt" in s):
            return True
    return False


def check_sentence(conn: sqlite3.Connection, sentence: str) -> dict[str, Any]:
    """One finding-shaped dict per sentence. Stage 1 never says 'covered'."""
    if is_derived_arithmetic(sentence):
        return {
            "sentence": sentence,
            "outcome": OUTCOME_DERIVED,
            "note": (
                "derived arithmetic is its own class — the product appears in no "
                "passage; reported separately from 'not covered'"
            ),
            "passages": [],
            "rank": None,
            "tool": "quotelock stage1 — citation checker, not an approval",
        }

    anchors = extract_anchors(sentence)
    passages = db.lookup_by_anchors(conn, anchors, limit=MAX_CANDIDATES + 1) if anchors else []

    # Also try significant verbatim substrings (≥20 chars) if no anchors hit
    if not passages and len(sentence) >= 20:
        # use a distinctive window
        window = sentence[:80].strip()
        passages = db.lookup_by_anchors(conn, [window[:40]], limit=MAX_CANDIDATES + 1) if len(window) >= 20 else []

    if not passages:
        return {
            "sentence": sentence,
            "outcome": OUTCOME_NOTHING,
            "note": "nothing in the whole corpus",
            "anchors": anchors,
            "passages": [],
            "rank": None,
            "tool": "quotelock stage1 — citation checker, not an approval",
        }

    # Present passages with ranks; still not "covered" — only passage match
    presented = []
    for i, p in enumerate(passages[:MAX_CANDIDATES]):
        presented.append(
            {
                "index": i,
                "coordinate": p["coordinate"],
                "text": p["text"],
                "text_fingerprint": p["text_fingerprint"],
                "link": p["link"],
                "rank": {
                    "code": p["rank_code"],
                    "label": p["rank_label"],
                    "numeric": p["rank_numeric"],
                    "binds": p["rank_binds"],
                },
                "title": p["title"],
            }
        )

    return {
        "sentence": sentence,
        "outcome": OUTCOME_PASSAGE,
        "note": "passage match (stage 1 never says covered)",
        "anchors": anchors,
        "passages": presented,
        "truncated": len(passages) > MAX_CANDIDATES,
        "rank": presented[0]["rank"],  # document rank of top match; model may not change
        "tool": "quotelock stage1 — citation checker, not an approval",
    }


def check_text(conn: sqlite3.Connection, text: str) -> list[dict[str, Any]]:
    return [check_sentence(conn, s) for s in split_sentences(text)]
