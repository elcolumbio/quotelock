# verbatim — seed

Not built yet. Working directory for an external coding agent.

| | File | Output |
|---|---|---|
| Phase 1 | `PROMPT-1-research.md` | `research/` — CORPORA.md, corpora.json, LANDSCAPE.md, EXTRACTION.md, NAMING.md, RECOMMENDATION.md |
| Phase 2 | `PROMPT-2-build.md` | the corruption suite first, then the engine |

## What it is

Prose in, one finding per sentence out: **the literal passage that supports it plus a link, or "not
covered".** Bring your own corpus. A citation checker, never an approval — it says "this sentence is
supported by that passage", never "this is fine".

Two rules produce the rest: **verbatim or nothing**, and **"not covered" is the default** — a tie is
a no.

## The claim it stands on

**Authority is a property of the document, assigned once at ingest, never decided per query and never
by the model.** A statute outranks a draft bill outranks a contract outranks your own product paper.
The model searches and quotes; it never grades.

Why that matters, in one pair of sentences: *"the insurer pays a €95 flat rate"* is a contract term
and literally provable. *"the statute provides for €95"* is invented. The only difference is which
document the evidence came from — and a model asked to weigh authority per query will eventually
merge them.

## The part that ships even if nothing else does

`verbatim-suite` — a public test set of the ways a document pipeline **silently falsifies** its
source. Not layout quality, not "did text come out", but whether the text still says what the
document said. Two real cases from the original, both of which produced literal quotations with
working links that misstated the source:

- An XML list marker fused into a number: `<DT>1.</DT>` + `347 Euro` became **1.347 Euro**. Not a
  mangled string anyone would notice — a plausible wrong number, under a verbatim quote linking to
  the very provision it misquotes. 279 paragraphs across 135 sections.
- A 60-character minimum length discarded 672 blocks, including 48 amending clauses — in a draft
  bill, the amending clause *is* the normative text, and it is shorter than most footers.

Plus the three hyphenation cases that look identical, and the four silent table falsifications that
all read fluently. We believe no public suite tests for any of this. Phase 1 checks.

## Where it comes from

`~/projects/stand` — a verbatim-citation engine over German care law, live, 2,742 passages. This
generalises the engine; that corpus stays private.

Background and the other briefs: `~/projects/personal/grok/README.md`.
