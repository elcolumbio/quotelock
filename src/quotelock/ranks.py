"""Document authority ranks — assigned once at ingest, never by the model.

Every document must have a rank before it can be ingested.
Draft/proposal uses a non-numeric grade so it can never be mistaken
for a rung on the numeric ladder.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Rank:
    """Authority grade of a document."""

    code: str
    label: str
    numeric: int | None  # None = non-numeric (draft); never comparable as a rung
    binds: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "code": self.code,
            "label": self.label,
            "numeric": self.numeric,
            "binds": self.binds,
        }

    def __str__(self) -> str:
        if self.numeric is None:
            return f"{self.code} ({self.label}; non-numeric; {self.binds})"
        return f"{self.code}/{self.numeric} ({self.label}; {self.binds})"


RANKS: dict[str, Rank] = {
    "binding_law": Rank(
        "binding_law",
        "binding law",
        100,
        "binds everyone in jurisdiction",
    ),
    "secondary": Rank(
        "secondary",
        "secondary regulation",
        80,
        "binds within regulatory scope",
    ),
    "draft": Rank(
        "draft",
        "draft or proposal",
        None,  # non-numeric on purpose
        "binds nobody",
    ),
    "contract": Rank(
        "contract",
        "contract or tender",
        40,
        "binds only its parties",
    ),
    "own_paper": Rank(
        "own_paper",
        "own internal paper",
        10,
        "binds nobody; it is us",
    ),
}


def require_rank(code: str) -> Rank:
    if code not in RANKS:
        raise ValueError(
            f"unknown rank {code!r}; refuse ingest. "
            f"known: {sorted(RANKS)}"
        )
    return RANKS[code]
