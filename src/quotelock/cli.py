"""quotelock CLI — citation checker, not an approval."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from quotelock import __version__
from quotelock.check import stage1, stage2
from quotelock.check.findings import write_ndjson
from quotelock.corpus import db
from quotelock.corpus.loader import build_corpus, default_paths
from quotelock.corpus.refresh import refresh as refresh_sources


BANNER = "quotelock — citation checker, not an approval. Verbatim or nothing."


def _add_common(p: argparse.ArgumentParser) -> None:
    p.add_argument(
        "--db",
        type=Path,
        default=None,
        help="corpus sqlite path (default: data/corpus.db)",
    )


def cmd_check(args: argparse.Namespace) -> int:
    print(BANNER)
    root = Path.cwd()
    _, default_db = default_paths(root)
    db_path = args.db or default_db
    if not db_path.exists():
        print(
            f"ERROR: corpus store unreachable at {db_path}. "
            "Run `make corpus` first. (could not look ≠ nothing found)",
            file=sys.stderr,
        )
        return 2

    text = Path(args.file).read_text(encoding="utf-8")
    conn = db.connect(db_path)
    findings = stage1.check_text(conn, text)

    if args.refute:
        model = None
        if args.force_index is not None:
            model = stage2.ForcedIndexModel(args.force_index)
        findings = [stage2.refute(f, model=model) for f in findings]

    for f in findings:
        _print_finding(f)

    if args.out:
        write_ndjson(Path(args.out), findings)
        print(f"\nwrote findings → {args.out}")

    conn.close()
    return 0


def _print_finding(f: dict) -> None:
    print("-" * 60)
    print(f"sentence: {f['sentence']}")
    print(f"outcome:  {f['outcome']}")
    print(f"note:     {f.get('note', '')}")
    if f.get("rank"):
        r = f["rank"]
        print(
            f"rank:     {r.get('code')} "
            f"(numeric={r.get('numeric')}; {r.get('binds')})"
        )
    if f.get("quotation"):
        q = f["quotation"]
        print(f"quote:    {q['text'][:200]}")
        print(f"link:     {q.get('link')}")
        print(f"coord:    {q.get('coordinate')} fp={q.get('text_fingerprint')}")
    elif f.get("passages"):
        for p in f["passages"][:3]:
            print(f"  [{p['index']}] {p['coordinate']}: {p['text'][:120]}…")
            print(f"       link={p.get('link')} rank={p['rank']['code']}")
    print(f"tool:     {f.get('tool', BANNER)}")


def cmd_check_extraction(args: argparse.Namespace) -> int:
    from suite.cli import main as suite_main

    argv = [args.pipeline]
    if args.expect_fail:
        argv.append("--expect-fail")
    return suite_main(argv)


def cmd_corpus(args: argparse.Namespace) -> int:
    print(BANNER)
    root = Path.cwd()
    sources, default_db = default_paths(root)
    db_path = args.db or default_db
    stats = build_corpus(
        sources,
        db_path,
        min_documents=args.min_documents,
        min_passages=args.min_passages,
    )
    print(
        f"built {stats['documents']} docs / {stats['passages']} passages → {stats['db']}"
    )
    print(f"ranks: {stats['ranks']}")
    return 0


def cmd_refresh(args: argparse.Namespace) -> int:
    print(BANNER)
    sources = Path.cwd() / "sources"
    stats = refresh_sources(sources)
    print(
        f"refreshed {len(stats['manifest'])} manifest entries; "
        f"live_fetch={stats['fetched_live']}"
    )
    return 0


def cmd_fresh(args: argparse.Namespace) -> int:
    from quotelock.freshness import check_freshness

    print(BANNER)
    root = Path.cwd()
    _, default_db = default_paths(root)
    db_path = args.db or default_db
    return check_freshness(db_path, root / "sources")


def cmd_html(args: argparse.Namespace) -> int:
    from quotelock.html_surface import render_index

    print(BANNER)
    out = Path(args.out)
    render_index(out, db_path=args.db)
    print(f"wrote {out}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="quotelock",
        description=BANNER,
    )
    p.add_argument("--version", action="version", version=f"quotelock {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    c = sub.add_parser("check", help="check a text file (stage 1; --refute for stage 2)")
    _add_common(c)
    c.add_argument("file", type=Path)
    c.add_argument("--refute", action="store_true", help="run stage 2 refute pass")
    c.add_argument(
        "--force-index",
        type=int,
        default=None,
        help="test helper: force stage2 model to return this index",
    )
    c.add_argument("--out", type=Path, help="write NDJSON findings")
    c.set_defaults(func=cmd_check)

    ce = sub.add_parser(
        "check-extraction",
        help="run corruption suite against a pipeline (naive|correct)",
    )
    ce.add_argument("pipeline", nargs="?", default="correct")
    ce.add_argument("--expect-fail", action="store_true")
    ce.set_defaults(func=cmd_check_extraction)

    corp = sub.add_parser("corpus", help="build corpus DB from sources/ (offline)")
    _add_common(corp)
    corp.add_argument("--min-documents", type=int, default=1)
    corp.add_argument("--min-passages", type=int, default=3)
    corp.set_defaults(func=cmd_corpus)

    ref = sub.add_parser("refresh", help="fetch sources (only networked step)")
    ref.set_defaults(func=cmd_refresh)

    fr = sub.add_parser("fresh", help="freshness check; exit 1 if a source moved")
    _add_common(fr)
    fr.set_defaults(func=cmd_fresh)

    h = sub.add_parser("html", help="write self-contained HTML surface")
    _add_common(h)
    h.add_argument("--out", type=Path, default=Path("html/index.html"))
    h.set_defaults(func=cmd_html)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
