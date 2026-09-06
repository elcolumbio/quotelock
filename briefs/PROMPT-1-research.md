# PHASE 1 — corpora with stable anchors, and who already does this

Research pass, no code. Everything carries a URL and a fetch date; write `unverified` rather than
guessing.

## What is being built

A checker that takes a piece of prose and answers, per sentence: **is this actually in a document we
hold, and exactly where?** — with the literal passage and a link, or "not covered". Bring your own
corpus. It is a citation checker, never an approval: it says "this sentence is supported by that
passage", never "this is legally fine".

## Survey 1 — corpora

For a corpus to work here it needs three things, and the second is the one that eliminates most
candidates:

1. **Machine-readable** — structured XML or similar, not only rendered HTML or PDF.
2. **A stable anchor per citable unit**, so a finding links to the section itself rather than to a
   front page. Germany's `gesetze-im-internet.de` has `…/sgb_11/__45.html`; that property is why it
   was chosen over better-looking alternatives.
3. **A licence that permits redistribution of derived works**, quoted and linked.

Assess at least: `gesetze-im-internet.de` and `rechtsprechung-im-internet.de` (DE); EUR-Lex and its
CELLAR/SPARQL access (EU); `legislation.gov.uk` (UK — check its API and URI scheme carefully, it is
reputedly the best of its kind); the US Code, eCFR and govinfo (US); the equivalents for Austria
(RIS), Switzerland (Fedlex), Canada, Australia, Ireland. Also look beyond law: standards bodies,
regulator guidance, clinical guideline registries, and any domain that publishes normative text with
citable units.

For each: format, anchor scheme, bulk vs API access, update cadence, whether a "last amended" stamp is
exposed per document, and the licence verdict.

**Also record, per source, whether it publishes a version history**, because a corpus without a
visible date lies confidently after an amendment.

## Survey 2 — who already does this, and what they get wrong

Look at: retrieval-augmented-generation libraries that claim citations; attributed-question-answering
research and its benchmarks; commercial claim-substantiation and copy-compliance tools (regulated
marketing — pharma, financial services, supplements — is where money already changes hands); legal
citators; fact-checking systems.

For each, answer one question above all others: **does the model get to decide how authoritative a
source is?** Our claim is that it must not — authority is a property of the document, assigned once
at ingest. Find out who does it the other way and what goes wrong. If something already does this
properly, say so early and plainly.

## Survey 3 — extraction, which is where the real damage happens

Find out what is known about **silent corruption in document extraction**: PDF column handling,
hyphenation, XML list markers, table reconstruction. Look for published test suites or benchmarks for
extraction *fidelity* — not layout quality, not "did it produce text", but whether the text it
produced still says what the document said.

We believe no such public suite exists. If that is right, building one is the most valuable thing in
this project. If it is wrong, find it and report it, because using it beats writing one.

## Deliverables

Into `research/`, or in full if you have no working tree: `CORPORA.md` + `corpora.json` (with
`may_redistribute` and the quoted licence), `LANDSCAPE.md`, `EXTRACTION.md`, `NAMING.md` (is
`verbatim` free on PyPI and GitHub; three alternatives), `RECOMMENDATION.md` (which corpus the
reference implementation uses, and the single biggest risk).
