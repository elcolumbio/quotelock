# RECOMMENDATION — verbatim Phase 1

**Date:** 2026-09-06  
**Inputs:** `CORPORA.md` + `corpora.json`, `LANDSCAPE.md`, `EXTRACTION.md`, `NAMING.md`.

## Reference corpus: **gesetze-im-internet.de**

Build the v1 reference adapter against **Gesetze im Internet** (DE).

Why:

1. Stable per-section anchors (`…/sgb_11/__45.html`) — the property that killed most candidates.
2. Machine-readable XML + TOC; free Weiterverwendung / UrhG §5.
3. **Stand** stamps per act — freshness can exit 1 when a source moves.
4. Matches the private `stand` origin story without shipping that corpus.

**Second adapter to design for (not build first):** [legislation.gov.uk](https://www.legislation.gov.uk/) — best-in-class URI scheme (`/section/N/data.xml`), dated versions, OGL v3.0. Use it as the multi-jurisdiction template.

**Third:** Austrian RIS (ELI section URIs, CC BY 4.0, keyless API).

**Avoid as free FOSS packs:** Fedlex (Art. 49(h) fee for redistribution), CanLII bulk, ICD-11 BY-ND, ISO.

## Does anyone already do this?

**No.** Nobody ships a general open citation checker that freezes document rank at ingest and only answers “literal passage + link + rank / not covered”.

Closest relatives:

- **TRACE** (protocol draft) — freezes `source_authority` at ingest; not a product.
- **Shepard’s / KeyCite** — document-property pattern, different problem (good-law).
- **Veeva / Vodori** — curated claim libraries; they are *approval* systems, which this project explicitly is not.
- RAG “citations” — model + retriever decide what counts; wrong architecture.

## Extraction: build `verbatim-suite` first

No public suite tests silent falsification of source *meaning* under the classes that break a citator. Nearby OCR/layout benches (olmOCR-bench, DocFailBench) are relatives, not substitutes.

Ship the suite even if the engine slips: fixtures for list-marker→number fusion (esp. German `1.347`), length filters deleting amending clauses, the hyphen triad, fluent table falsifications, multi-column reading-order interleave.

## Naming: do not ship as `verbatim`

PyPI `verbatim` is an active ASR project; GitHub is crowded in citation/NLP; commercial Verbatim AI brands exist.

**Recommend `quotelock`** (PyPI appeared free on 2026-09-06). Runners-up: `spancite`, `groundquote`. Re-check PyPI before publishing. Keep “verbatim” as the *rule* in docs (“verbatim or nothing”), not the package name.

## Single biggest risk

**A fluent false quote with a working link** — the extraction layer, not the model. Stage 1 cannot invent; stage 2 can only index presented passages; the suite must fail naive pipelines on the known corruption classes. Second risk: shipping under `verbatim` and colliding with KR Labs / Petit / Verbatim AI.

## Phase 2 go / no-go

**Go.** Reference corpus = GII; name = `quotelock` (pending your OK); build **corruption suite before the engine**; authority ladder mandatory at ingest; no vector DB in v1.

## Three things to build next (ranked)

1. **`quotelock` / `verbatim-suite`** — public fidelity fixtures + `check-extraction` CLI. Highest unique value; strangers can PR cases day one.
2. **GII corpus loader with mandatory per-document rank** — deterministic stage 1 lookup; findings as NDJSON with coordinate+fingerprint.
3. **Stage 2 refute pass + freshness timer** — model only indexes presented list; exit 1 when Stand/fingerprint moves.
