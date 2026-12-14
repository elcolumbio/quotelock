"""Run corruption suite cases against a named pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

from suite.cases import all_cases
from suite.pipelines import PIPELINES


ExtractFn = Callable[[dict[str, Any]], dict[str, Any]]


@dataclass
class AssertionResult:
    ok: bool
    assertion: dict[str, Any]
    detail: str = ""


@dataclass
class CaseResult:
    case_id: str
    class_id: str
    title: str
    passed: bool
    assertion_results: list[AssertionResult] = field(default_factory=list)
    extract: dict[str, Any] | None = None
    error: str | None = None


def check_assertion(assertion: dict[str, Any], extract: dict[str, Any]) -> AssertionResult:
    typ = assertion["type"]
    text = extract.get("text") or ""
    blocks = extract.get("blocks") or []
    rows = extract.get("rows")
    row_count = extract.get("row_count")

    if typ == "contains":
        ok = assertion["value"] in text
        return AssertionResult(ok, assertion, f"needle={assertion['value']!r} in text={text!r}")

    if typ == "not_contains":
        ok = assertion["value"] not in text
        return AssertionResult(ok, assertion, f"forbidden={assertion['value']!r} in text={text!r}")

    if typ == "contains_in_blocks":
        ok = any(assertion["value"] in b for b in blocks)
        return AssertionResult(ok, assertion, f"needle in blocks={blocks!r}")

    if typ == "row_count_gte":
        n = row_count if row_count is not None else (len(rows) if rows is not None else 0)
        ok = n >= assertion["value"]
        return AssertionResult(ok, assertion, f"row_count={n}")

    if typ == "row_cells_equal":
        idx = assertion["index"]
        expected = assertion["value"]
        if rows is None or idx >= len(rows):
            return AssertionResult(False, assertion, "row missing")
        got = rows[idx]
        # rows may be tuples (left, right) or lists of cells
        if isinstance(got, (list, tuple)) and len(got) == len(expected):
            ok = list(got) == list(expected)
        else:
            ok = False
        return AssertionResult(ok, assertion, f"got={got!r} expected={expected!r}")

    return AssertionResult(False, assertion, f"unknown assertion type {typ}")


def run_case(case: dict[str, Any], extract_fn: ExtractFn) -> CaseResult:
    try:
        extract = extract_fn(case["fixture"])
    except Exception as exc:  # noqa: BLE001 — suite must report pipeline crashes
        return CaseResult(
            case_id=case["id"],
            class_id=case["class"],
            title=case["title"],
            passed=False,
            error=str(exc),
        )
    results = [check_assertion(a, extract) for a in case["assertions"]]
    return CaseResult(
        case_id=case["id"],
        class_id=case["class"],
        title=case["title"],
        passed=all(r.ok for r in results),
        assertion_results=results,
        extract=extract,
    )


def run_suite(pipeline_name: str) -> list[CaseResult]:
    if pipeline_name not in PIPELINES:
        raise SystemExit(
            f"unknown pipeline {pipeline_name!r}; choose from {sorted(PIPELINES)}"
        )
    fn = PIPELINES[pipeline_name]
    return [run_case(c, fn) for c in all_cases()]


def expect_naive_fails_correct_passes() -> tuple[list[CaseResult], list[CaseResult]]:
    """Definition-of-done helper: naive must fail every case; correct must pass all."""
    naive = run_suite("naive")
    correct = run_suite("correct")
    return naive, correct
