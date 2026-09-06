# AGENTS.md — rules for any agent working in this repo

This repo is deliberately empty of secrets. Nothing in it is confidential, nothing here talks to a
private system, and no credential belongs in it — not in a file, not in an example, not in a test.

## The task

`PROMPT-1-research.md` runs first and writes into `research/`. It finds corpora that are openly
licensed **and** carry stable per-section anchors — that second property eliminates most candidates.
`PROMPT-2-build.md` builds the engine on a corpus phase 1 cleared. Read the research output first.

**Build the corruption suite before the engine.** It is the part strangers will use on day one, and
it should ship even if nothing else does.

## Scope

- Work **only inside this repository**. Do not read, write or list anything outside it, and do not
  walk up to a parent directory. There is nothing here that needs the rest of the machine.
- Do not push to any remote. Commit locally; a human reads the diff before anything is published.
- Do not add telemetry, analytics, or any call-home. Do not upload repository contents anywhere.

## How the code is written

- Python, run as `uv run python -m <module>`. A `Makefile` is the source of truth for how to run
  anything; every command shown in the README exists as a make target.
- Standard library first. Every third-party dependency is justified in one line of comment in
  `pyproject.toml`. SQLite for append-only state (`PRAGMA busy_timeout=30000`); DuckDB only if an
  analytical query genuinely needs it; never both over the same data.
- HTML deliverables are self-contained: f-strings, `html.escape`, inline CSS. No Jinja, no framework,
  no build step, no JS requirement to read a page.
- English throughout — code, comments, commits, README, site copy. This repo has an international
  audience.
- Commit messages: one lower-case line saying what changed and why. No `feat:` prefixes.
- Tests use real fixtures captured from live responses, committed once. Never mock a fetcher against
  a hand-written dict that has never existed in the wild.

## How the data is treated

- **Rank is a property of the document, assigned once at ingest.** The model searches and quotes; it
  never grades authority, and it may not change a rank it is shown. A document without a rank cannot
  be ingested.
- Every finding carries its literal passage, a link, the rank, and the retrieval date.
- A failure is stored as a failure, never as a result. An errored fetch is `status='error'` and does
  not count as covered — otherwise an outage reads later as "this employer posts nothing".
- **Verbatim or nothing**, and **"not covered" is the default** — a tie is a no.
- A corpus that promises verbatim never improves its source. Typos, broken numbering and typed
  hyphenation stay as they are.
- A statement with no evidence is never stored. A gap beats an unsupported entry.
- A query that cannot reach its store throws; it never returns an empty list. "Nothing found" and
  "could not look" are different sentences.
- Anything scheduled is a systemd user timer with `Persistent=true`, never cron. The freshness check
  exits 1 when a source has moved — deliberately a failure, because a failed unit is visible and a
  log line is not.
- The build reads only from `sources/` and never touches the network. Refreshing is a separate,
  visible command that makes a commit.
- No personal data at any point. Names and contact details found in postings are dropped at ingest,
  not filtered at render.
- Nothing behind a login, paywall or bot gate is ever fetched. `robots.txt` is obeyed by the code that
  actually does the fetching, not by a separate checker that ignores it.
