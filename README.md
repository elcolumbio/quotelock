# quotelock

**quotelock is a citation checker, not an approval.**  
Prose in, one finding per sentence out: the **literal passage** that supports it, plus a **link** and the document’s **rank**, or **not covered**. It never says a claim is fine, compliant, or cleared to publish.

Two rules produce everything else:

- **Verbatim or nothing.** Source text is never paraphrased — only shown as it stands. A corpus that promises verbatim may not “improve” its source.
- **Not covered is the default.** A tie is a no.

Package / CLI / repo name: **quotelock** (the word *verbatim* is the rule in the docs, not the package — PyPI/GitHub collision).

Phase 1 research lives in [`research/`](research/) (corpora, landscape, extraction corruption classes, naming, recommendation). Build briefs in [`briefs/`](briefs/).

## Why rank belongs to the document

Authority is assigned **once, at ingest**, as a property of the document — never per query, never by the model. A statute outranks a draft bill outranks a contract outranks your own paper. The model searches and quotes; it never grades.

| Rank | Numeric | Binds |
| --- | --- | --- |
| binding law | 100 | everyone in jurisdiction |
| secondary regulation | 80 | within regulatory scope |
| draft or proposal | *non-numeric* | nobody |
| contract or tender | 40 | only its parties |
| own internal paper | 10 | nobody (it is us) |

Draft is deliberately non-numeric so it can never be mistaken for a rung on the ladder.

## Corruption suite (ships alone)

Silent falsification lives in the **extraction layer**, not the model. The public suite under `suite/` has one case per known class from the research:

| Class | What it catches |
| --- | --- |
| C1 | List-marker fusion into German numbers (`1.` + `347` → must not become `1.347`) |
| C2 | Length thresholds deleting short amending clauses |
| C3 | Hyphen triad: soft break / real compound / suspended hyphen |
| C4 | Table falsifications (wrong columns, header-deleted rows, author merge, space-joined compounds) |
| C5 | Multi-column reading-order interleave |

Includes a **naive** pipeline that fails every case and a **correct** parse that passes.

```bash
make check-extraction-naive   # must fail all cases (exit 0 = expected)
make check-extraction         # correct must pass all
# or:
uv run python -m quotelock check-extraction naive
uv run python -m quotelock check-extraction correct
```

## Quick start

```bash
# optional: create venv + install (pytest via optional dev extra)
uv sync --extra dev

# Optional network update. Skip this to use the bundled snapshot.
# make refresh

# offline corpus build (aborts if implausibly small)
make corpus

# check a text file
echo 'Die Würde des Menschen ist unantastbar.' > /tmp/claim.txt
make check FILE=/tmp/claim.txt

# stage 2 checks for one literal match offline
make refute FILE=/tmp/claim.txt

make html    # self-contained html/index.html
make test
make fresh   # exit 1 if a source fingerprint moved
```

Reference corpus adapter: **gesetze-im-internet.de** (see `research/RECOMMENDATION.md`). `make corpus` reads **only** from `sources/` — no network. `make refresh` is the only networked command.

## Architecture (two stages)

1. **Stage 1 (deterministic).** Pull checkable anchors (figures, citations, terms) and look them up. Never says “covered” — only passage match or nothing in the corpus.
2. **Stage 2 (refute).** The offline checker looks for a complete sentence or numbered item in exactly one passage. Swapped values, ties and more than 20 candidates return `not_covered`. Paraphrases and changes to punctuation can also miss. A custom model can select only an index into the supplied list. The original source fixes the rank.

After upgrading, run `make corpus` to replace any database built with the former demo documents. Each source needs an explicit rank in `sources/manifest.json`. Build failures preserve the previous database.

Findings are **NDJSON** with **citation coordinate + text fingerprint** (not database row ids). Inserting a paragraph must not shift evidence.

## Capability limits (by audience)

| Audience | Can check | Cannot |
| --- | --- | --- |
| Legal / policy researchers | Literal passage support in the loaded corpus | Legal advice; good-law status; publish approval |
| Product / claims teams | Passage match + ingest rank | Compliance verdicts; marketing clearance |
| Clinicians / patients | — (out of scope) | Clinical or medical guidance |
| Engineers | Extraction fidelity suite; stage-1 anchors | Vector/fuzzy retrieval in v1 |

**Out of scope:** legal advice, approval/compliance verdicts, clinical guidance, automatic corpus discovery, storing user-submitted texts, user profiles, telemetry.

## Development

- Python 3.11+, [`uv`](https://github.com/astral-sh/uv), Makefile as source of truth
- Standard library first; every third-party dep justified in `pyproject.toml` comments
- SQLite corpus DB is a **build artefact** (gitignored), never hand-edited
- HTML: f-strings + `html.escape` + inline CSS — no Jinja, no framework
- License: MIT

```bash
make all   # suite DoD + corpus + tests + html
```
