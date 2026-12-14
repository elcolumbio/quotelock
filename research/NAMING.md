# Naming research: `verbatim`

**Fetch date:** 2026-09-06  
**Verdict:** **Not free enough.** Prefer a distinctive compound.

Summary: PyPI taken (active ASR), GitHub crowded in citation/NLP, Node registry taken (stale), commercial Verbatim AI brands exist.

---

## 1. PyPI package name verbatim

- Taken: YES
- URL: https://pypi.org/project/verbatim/
- Latest: v1.3.6 uploaded 2026-06-17
- Author: Gaspard Petit <gaspardpetit@gmail.com>
- Repo: https://github.com/gaspardpetit/verbatim
- What: Multilingual speech-to-text / ASR
- Activity: Active 2025-2026; about 530 downloads/month
- License: MIT

### Related PyPI names

- verbatim-ai v0.13.2 (2026-06-16): https://pypi.org/project/verbatim-ai/
  AI memory for meetings/Slack; GitHub qatcod/verbatim.
  Renamed FROM verbatim because Petit owned PyPI name (commit b6c203d, 2026-05-19).
  Still brands as Verbatim; CLI/import remain verbatim.
- verbatim-rag v0.2.8: https://pypi.org/project/verbatim-rag/
  KR Labs extractive RAG with source spans + citations (Python, NLP).
- verbatimeter v0.1.3: https://pypi.org/project/verbatimeter/
  Deterministic groundedness / quotation matching gate.

Implication: hyphenated verbatim-* is noisy. pip install verbatim never hits a new project.

---

## 2. GitHub / common orgs

Exact or near-exact verbatim repos (esp. Python citation/NLP):

- gaspardpetit/verbatim: ASR/STT; owns PyPI; ~42 stars
- qatcod/verbatim: meeting memory; PyPI as verbatim-ai
- KRLabsOrg/verbatim-rag: extractive RAG + citations; ~203 stars; ACL BioNLP 2025
- KRLabs ecosystem: verbatim-client, verbatim-mcp, verbatim-skill, acl-verbatim
- verbatim-citation-gate: RAG quote verification tool

Implication: crowded in citation/NLP. New repo named verbatim confusable with KR Labs or qatcod.

---

## 3. Node package registry (npmjs.com)
- Taken: YES
- Package: https://www.npmjs.com/package/verbatim
- latest tag 0.0.1; canary tag 0.1.9
- Author: Alan Gutierrez
- What: JS typed-object serialization (earlier: callback record/replay)
- Last publish: 2022-02-07 (0.1.9); registry modified 2022-06-28; stale, not NLP
- Also: jstransformer-verbatim (pass-through transformer)

Relevance: only if shipping a JS/TS client. Mild brand collision.

---

## 4. Domains / commercial brand vibes (note only — do not register)

Observed at fetch date:

- https://www.verbatim-ai.com/ — commercial Verbatim AI chat-with-data / RAG agents
- https://www.verbatim.cloud/ — interview transcript to product intelligence SaaS
- https://docs.verbatim.io/ — unrelated EVM L1 blockchain docs
- Historical Verbatim consumer storage/media brand — generic English word; still diligence for commercial use

verbatim.dev and similar: contested brand space; WHOIS-check before relying on a clean .dev story.

---

## 5. Overall: is verbatim free enough?

- PyPI verbatim: No — active ASR project
- GitHub name in citation/NLP: No — crowded (RAG, citation gate, meeting AI)
- Node package registry verbatim: No — taken (stale, unrelated)
- Brand / product space: Crowded — multiple AI products already use Verbatim

Recommendation: Do not ship under bare verbatim. Pick a compound that signals exact-quote / span / citation grounding without colliding with KR Labs, qatcod, Petit ASR, or Verbatim AI SaaS.

---

## 6. Three alternative names

Quick PyPI JSON probe on 2026-09-06 returned HTTP 404 (name appears available) for: quotelock, spancite, groundquote, exactspan, citespan, sourcebond, literalcite. Re-check before publishing.

### 1. quotelock (top pick)

- Rationale: Short, memorable, pronounceable. Evokes locking model output to source quotations — clear for citation/grounding tools without the overloaded word verbatim.
- Avoids: Legal/storage Verbatim trademarks and big AI products named Verbatim / Verbatim AI / Verbatim RAG.
- Caveat: Confirm no app-store or trademark hit in target jurisdictions before commercial branding.

### 2. spancite

- Rationale: Names the technical unit (text span) + the user-facing job (cite). Fits extractive RAG / offset-backed citation libraries; distinct from BibTeX checkers citegate and citesure.
- Avoids: Meeting-memory and ASR Verbatim products; low collision with legal AI brands.

### 3. groundquote

- Rationale: Speaks the goal — ground answers in quotes — without verbatim, RAG, or gate clutter. Easy slogan: ground every claim in a quote.
- Avoids: Overlap with verbatimeter / verbatim-citation-gate naming patterns while staying in the same semantic neighborhood.

---

## 7. Decision summary

- Is verbatim free enough to use? **No**
- Top alternative: **quotelock**
- Runner-ups: spancite, groundquote
