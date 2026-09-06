"""Corruption suite DoD: naive fails all, correct passes all."""

from suite.runner import run_suite


def test_naive_fails_every_case():
    results = run_suite("naive")
    assert results, "suite must have cases"
    passed = [r.case_id for r in results if r.passed]
    assert not passed, f"naive unexpectedly passed: {passed}"


def test_correct_passes_every_case():
    results = run_suite("correct")
    failed = [r.case_id for r in results if not r.passed]
    assert not failed, f"correct failed: {failed}"


def test_suite_covers_required_classes():
    results = run_suite("correct")
    classes = {r.class_id for r in results}
    assert {"C1", "C2", "C3", "C4", "C5"} <= classes
    assert len(results) >= 10
