"""Stage 2 — refute pass. Model only indexes the presented list.

Constraints:
- sees only the sentence + presented passages
- answer is an index into the list; out-of-list → not covered
- tasked to refute; tie loses
- may not change rank

When no model API is configured, a deterministic stub applies a strict
substring refute: keep index only if the sentence's anchors appear in
that passage; otherwise not covered. The out-of-list path is always tested.
"""

from __future__ import annotations

import os
import re
from typing import Any, Protocol


OUTCOME_NOT_COVERED = "not_covered"
OUTCOME_CONFIRMED = "passage_confirmed"  # still not an approval


class RefuteModel(Protocol):
    def choose_index(self, sentence: str, passages: list[dict[str, Any]]) -> int | None:
        """Return index into passages, or None / out-of-range → not covered."""


class StubRefuteModel:
    """Deterministic refute stub — no network.

    Returns the first passage index whose text contains a strong overlap
    with the sentence; otherwise None (not covered). Never invents.
    """

    def choose_index(self, sentence: str, passages: list[dict[str, Any]]) -> int | None:
        if not passages:
            return None
        # Extract content words (≥4 chars)
        words = [w.lower() for w in re.findall(r"[A-Za-zÄÖÜäöüß0-9§]{4,}", sentence)]
        if not words:
            return None
        best_i = None
        best_score = 0
        for i, p in enumerate(passages):
            text = (p.get("text") or "").lower()
            score = sum(1 for w in words if w.lower() in text)
            if score > best_score:
                best_score = score
                best_i = i
        # refute bias: require majority of content words
        if best_i is None or best_score < max(1, len(words) // 2):
            return None
        return best_i


class ForcedIndexModel:
    """Test double: always returns a fixed index (for out-of-list tests)."""

    def __init__(self, index: int):
        self.index = index

    def choose_index(self, sentence: str, passages: list[dict[str, Any]]) -> int | None:
        return self.index


def get_model() -> RefuteModel:
    """Optional real model via env; default stub."""
    # Interface reserved for future API; no key required for stub.
    _ = os.environ.get("QUOTELOCK_MODEL_API_KEY")
    return StubRefuteModel()


def refute(
    stage1_finding: dict[str, Any],
    model: RefuteModel | None = None,
) -> dict[str, Any]:
    """Apply stage 2 to a stage-1 finding. Rank is copied, never changed."""
    model = model or get_model()
    finding = dict(stage1_finding)
    finding["tool"] = "quotelock stage2 — citation checker, not an approval"
    finding["stage2"] = True

    if finding.get("outcome") == "derived_arithmetic":
        return finding

    passages = finding.get("passages") or []
    if not passages:
        finding["outcome"] = OUTCOME_NOT_COVERED
        finding["note"] = "not covered (nothing to refute against)"
        finding["chosen_index"] = None
        return finding

    raw_index = model.choose_index(finding["sentence"], passages)

    # Out-of-list or None → not covered
    if raw_index is None or not isinstance(raw_index, int):
        finding["outcome"] = OUTCOME_NOT_COVERED
        finding["note"] = "not covered (model declined / tie loses)"
        finding["chosen_index"] = raw_index
        finding["passages"] = passages  # still show what was presented
        return finding

    if raw_index < 0 or raw_index >= len(passages):
        finding["outcome"] = OUTCOME_NOT_COVERED
        finding["note"] = (
            f"not covered (index {raw_index} outside presented list "
            f"of length {len(passages)})"
        )
        finding["chosen_index"] = raw_index
        return finding

    chosen = passages[raw_index]
    # Rank comes from corpus; model may not change it
    finding["outcome"] = OUTCOME_CONFIRMED
    finding["note"] = "passage confirmed by refute pass (not an approval)"
    finding["chosen_index"] = raw_index
    finding["rank"] = chosen["rank"]  # same document rank; not model-assigned
    finding["quotation"] = {
        "coordinate": chosen["coordinate"],
        "text": chosen["text"],
        "text_fingerprint": chosen["text_fingerprint"],
        "link": chosen["link"],
    }
    return finding
