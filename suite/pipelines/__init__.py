"""Reference pipelines: naive (must fail suite) and correct (must pass)."""

from suite.pipelines.naive import naive_extract
from suite.pipelines.correct import correct_extract

PIPELINES = {
    "naive": naive_extract,
    "correct": correct_extract,
}

__all__ = ["PIPELINES", "naive_extract", "correct_extract"]
