"""Stage 2 — refute pass. Model only indexes the presented list.

Constraints:
- sees only the sentence + presented passages
- answer is an index into the list; out-of-list → not covered
- tasked to refute; tie loses
- may not change rank

The offline stub requires one unambiguous literal sentence or list item.
It cannot establish semantic support for paraphrases.
"""

from __future__ import annotations

from copy import deepcopy
import re
from typing import Any, Protocol


OUTCOME_NOT_COVERED = "not_covered"
OUTCOME_CONFIRMED = "passage_confirmed"  # still not an approval


class RefuteModel(Protocol):
    def choose_index(self, sentence: str, passages: list[dict[str, Any]]) -> int | None:
        """Return index into passages, or None / out-of-range → not covered."""


class StubRefuteModel:
    """Compare complete units of text. Word overlap can silently swap list values."""

    def choose_index(self, sentence: str, passages: list[dict[str, Any]]) -> int | None:
        claim = " ".join(sentence.split())
        if not any(c.isalpha() for c in claim):
            return None

        # A GII paragraph can begin with "(1)". Numbered list items such as
        # "1. 347 Euro …, 2. 599 Euro …" use a comma before the next marker.
        # Keep every number and qualifier intact, including a trailing negation.
        start = r"(?:^|[.!?] )(?:\(\d+[a-z]?\) )?"
        end = r"(?= |$)" if claim.endswith(("?", "!")) else r"(?=$|\.(?: |$)|[,;] \d+\. )"
        literal = re.compile(start + re.escape(claim.removesuffix(".")) + end)
        match = None
        for i, passage in enumerate(passages):
            text = " ".join((passage.get("text") or "").split())
            if literal.search(text):
                if match is not None:
                    return None  # two passages match, regardless of presentation order
                match = i
        return match


class ForcedIndexModel:
    """Test double: always returns a fixed index (for out-of-list tests)."""

    def __init__(self, index: int):
        self.index = index

    def choose_index(self, sentence: str, passages: list[dict[str, Any]]) -> int | None:
        return self.index


def get_model() -> RefuteModel:
    """Only the deterministic offline checker ships here."""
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

    # A declined choice carries no selected quotation or rank. Candidate ranks
    # remain visible on their original passages for inspection.
    finding.pop("quotation", None)
    finding["rank"] = None
    passages = finding.get("passages") or []
    if finding.get("truncated"):
        finding["outcome"] = OUTCOME_NOT_COVERED
        finding["note"] = "not covered (too many candidates to rule out a tie)"
        finding["chosen_index"] = None
        return finding
    if not passages:
        finding["outcome"] = OUTCOME_NOT_COVERED
        finding["note"] = "not covered (nothing to refute against)"
        finding["chosen_index"] = None
        return finding

    # A model may choose an index, never edit the evidence or extend the list.
    raw_index = model.choose_index(finding["sentence"], deepcopy(passages))

    # Out-of-list or None → not covered
    if type(raw_index) is not int:  # Python booleans also satisfy isinstance(x, int)
        finding["outcome"] = OUTCOME_NOT_COVERED
        finding["note"] = "not covered (model declined / tie loses)"
        finding["chosen_index"] = None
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
