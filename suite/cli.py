"""CLI entry for `quotelock check-extraction` and `python -m suite`."""

from __future__ import annotations

import argparse
import sys

from suite.pipelines import PIPELINES
from suite.runner import run_suite


BANNER = (
    "quotelock check-extraction — citation fidelity suite "
    "(not an approval; verbatim or nothing)"
)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="quotelock check-extraction",
        description=BANNER,
    )
    p.add_argument(
        "pipeline",
        nargs="?",
        default="correct",
        help=f"pipeline name: {', '.join(sorted(PIPELINES))} (default: correct)",
    )
    p.add_argument(
        "--expect-fail",
        action="store_true",
        help="exit 0 if the pipeline FAILS cases (used for naive)",
    )
    p.add_argument(
        "--strict-naive",
        action="store_true",
        help="require naive to fail EVERY case (DoD mode)",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    print(BANNER)
    print(f"pipeline: {args.pipeline}")
    print()

    results = run_suite(args.pipeline)
    passed = sum(1 for r in results if r.passed)
    failed = len(results) - passed

    by_class: dict[str, list] = {}
    for r in results:
        by_class.setdefault(r.class_id, []).append(r)

    for class_id in sorted(by_class):
        print(f"== {class_id} ==")
        for r in by_class[class_id]:
            mark = "PASS" if r.passed else "FAIL"
            print(f"  [{mark}] {r.case_id}: {r.title}")
            if not r.passed:
                if r.error:
                    print(f"         error: {r.error}")
                for ar in r.assertion_results:
                    if not ar.ok:
                        print(
                            f"         assertion {ar.assertion['type']}: "
                            f"{ar.assertion.get('reason', '')} — {ar.detail}"
                        )
        print()

    print(f"summary: {passed}/{len(results)} passed, {failed} failed")

    if args.pipeline == "naive" or args.expect_fail or args.strict_naive:
        # naive must fail all cases
        if failed == len(results):
            print("naive pipeline failed every case (expected)")
            return 0
        print(
            "ERROR: naive pipeline unexpectedly passed "
            f"{passed} case(s); suite is too weak",
            file=sys.stderr,
        )
        return 1

    # correct (or other) must pass all
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
