# PHASE 2 — build `verbatim`

Read the research output first and build the reference corpus on a source it cleared.

## 1. What this is

An evidence checker. Prose in, one finding per sentence out: **the literal passage that supports it
plus a link, or "not covered".** The corpus is yours; the engine is domain-agnostic.

Two rules produce everything else:

- **Verbatim or nothing.** Source text is never paraphrased, only shown as it stands.
- **"Not covered" is the default.** A tie is a no.

It is a citation checker, not an approval. That distinction goes in the README's first paragraph and
into the output of every command.

## 2. The architectural claim: rank belongs to the document

**Authority is assigned once, at ingest, as a property of the document — never decided per query and
never by the model.**

With a curated corpus this is simply true: a statute outranks a draft bill outranks a circular
outranks a contract outranks your own product paper. Encode it as a scale where the *reason* is the
document's identity, and put it on **every finding**, not in a table nobody reads.

The distinction that justifies it, from the original: *"the insurer pays a €95 flat rate"* is a
contract term and literally provable from the contract. *"the statute provides for €95"* is invented.
The only difference between those two sentences is which document the evidence came from. A model
asked to weigh authority per query will eventually merge them.

So the model **searches and quotes**. It never grades. A passage from a draft can never become law,
however convincing it sounds.

Provide at least: binding law · secondary regulation · draft or proposal (binds nobody, and give it a
non-numeric grade so it can never be mistaken for a rung on the ladder) · contract or tender document
(binds only its parties) · own internal paper (binds nobody, it is us). Let a corpus define its own
scale, but require every document to have one before it can be ingested.

## 3. The corruption suite — build this first, ship it even alone

The engine's promise is "verbatim or nothing". That promise is broken by the *extraction layer*, not
by the model, and it breaks silently. Two real cases from the original, both of which produced
**literal quotations, with working links, that misstated the source**:

**A list marker became a thousands separator.** In the source XML the counter of an enumeration is its
own element: `<DT>1.</DT><DD><LA>347 Euro …</LA></DD>`. Joined without a separator this yields

> "…amounts per calendar month to **1.347 Euro** … for care level **2,2.599 Euro**"

where the true figures are 347 / 599 / 800 / 990. Because German writes thousands with a full stop,
the result is not a mangled string that anyone would notice — it is a **plausible wrong number**, sitting
under a verbatim quote linking to the very provision it misquotes. 279 paragraphs across 135 sections
were affected.

Two lessons that outlive the case:
- **The separator belongs in the parse, not in a repair of the finished text.** One paragraph contained
  both "1.805" (an artefact) and "1 319" (genuine); afterwards they are indistinguishable.
- **Invert the rule:** everything except a short allow-list of inline markup counts as a text-flow
  boundary. A stray space is a blemish; a fused number is a false statement.

**A length threshold deleted the amending clauses.** In a draft bill, the amending command *is* the
normative text, and it is shorter than most footers:

```
43. § 45 Absatz 1 Satz 3 und 4 wird gestrichen.        ← 47 characters
```

A 60-character minimum discarded 672 blocks, among them 48 such commands and 112 of 113 section
headings. The consequence was not a visible gap but two invisible ones: an entire new section stood in
the corpus as an **anonymous** block, and rationale became indistinguishable from normative text —
precisely the confusion the whole project exists to prevent.

**Hyphenation, where three cases look identical:** a soft break (`Absiche-\nrung` → join, drop the
hyphen); a real compound (`Online-\nKurse` → keep the hyphen, no space); a suspended hyphen
(`An-\nund Zugehörige` → keep hyphen *and* space). The middle case is the expensive one: get it wrong
and the sentence carrying the central term becomes unfindable. Therefore **store the unsmoothed text
alongside the readable one** — a literal comparison must never depend on a single reading.

**Tables, where four attempts produced four silent falsifications, all of which read fluently:**
guessed column edges migrated words from one column into another; a page header detected by line width
deleted two rows outright (13 passages instead of 18); reading lines in document order merged two
different authors' text into a paragraph belonging to nobody, because the extractor emits columns
sequentially; joining lines with a space produced "Online- Pflegekurs", unfindable. The fixes were
measured column corridors and row assignment by **vertical position**, never by order.

**So: `verbatim-suite` is a standalone, public test set** — fixtures plus assertions, one case per
known corruption class, runnable against any extraction pipeline including ones that have nothing to
do with this project. Give it a CLI (`verbatim check-extraction <pipeline>`) and make contributing a
case the obvious first pull request. Every case must assert the *specific* corruption, not merely that
some text came out.

And one rule the suite enforces: **a corpus that promises verbatim may not improve its source.** If
the original has a typo, a broken section numbering or a typed hyphenation, it stays. Otherwise the
next comparison cannot find the sentence it meant to quote.

## 4. Two stages, and only one of them may involve a model

**Stage 1, deterministic, no model.** Pull the *checkable anchors* out of a sentence — figures,
citations, defined terms — and look them up in the corpus. Free, repeatable, and it cannot
hallucinate. Stage 1 **never says "covered"**: it says "here is the passage that matches" or "nothing
in the whole corpus".

**Stage 2, the refutation pass, the only place a model judges.** Constrain it hard:
- It sees **only** the sentence and the passages stage 1 found. No web, no rest of corpus, and it is
  instructed not to use its own knowledge of the domain.
- It cannot invent evidence: its answer is an **index into the presented list**. An index outside the
  list is discarded and becomes "not covered".
- It is tasked with **refuting**, not confirming. A tie loses.
- Rank comes from the corpus. The model is told the rank and may not change it.

That shape is what makes the tool safe to run with no human in the loop: stage 1 cannot invent, and
stage 2 can only reject or confirm something already found.

## 5. Two artefacts, and only one is reproducible

The **corpus** is disposable: rebuild it from `sources/` at any time, and keep the database out of
version control.

The **findings** are not. Each costs a research pass and an adversarial pass, comes from a model, and
will not fall out the same way twice — which is exactly why it gets written down. Keep them as NDJSON
in the repo, one line per statement, **with its quotation**, so that a diff after an amendment shows
the sentence that moved and not just a changed number.

In the original these lived in the disposable half for a while, with two invisible consequences: the
rebuild destroyed every one of them, and the deployed service never had a single one. Both looked like
an empty stock rather than a loss.

**A citation must not hang on a row id.** An autoincrement id from ingest order means an inserted
paragraph shifts everything after it, and a stored finding then points at a *different* provision —
quoted verbatim, with a working link, with a rank, and wrong. Reference by **citation coordinate plus
a fingerprint of the text**. On reload:

| | |
|---|---|
| passage gone | the evidence drops |
| passage present, text changed | evidence stays, statement marked `recheck` |
| no evidence left | the statement is **not loaded at all** |

## 6. Reproducibility: the network appears in exactly one step

The build reads **only** from `sources/`. Refreshing is a separate, visible command that produces a
commit.

This came from a failure worth repeating: a container build timed out against the source site and
produced a corpus containing **one** document. A build-time assertion caught it and aborted the
deploy — because a service with half a corpus answers "no finding" to every sentence while looking
exactly like a correctly working tool.

The deeper error was that the build touched the network at all: the same recipe would have shipped
*different law* three months later with no code change, making the deployment history worthless as a
record of what was served.

So: build-time assertions abort on an implausibly small corpus and on zero findings. An empty stock
must never be able to run.

## 7. The adversarial reader needs a calibrated severity, or it is a die

A reader that only has "fine" and "wrong" is not a judge. Measured in the original: of the first 13
statements, **all** came back "no objection", and the middle grade was awarded exactly zero times —
because the prompt described two outcomes and the middle grade existed only in a field description.
Anyone who found something had no language for "found, but not fatal" and reached for "wrong", which
deletes the topic. The same answer judged five times: four times wrong, once a refinement.

Three things fix it, and all three are mechanical:

1. **A test, not a feeling.** Strike every refuted sentence. Does the remainder still answer the
   question correctly? Then it is a *refinement*. Would something have to be **deleted**? *Wrong*.
   Would something only have to be **added**? *Refinement*.
2. **Say which half falls.** An error in the draft-law half does not make the current-law half wrong.
   Without this field, one drags down the other.
3. **A rejection has consequences.** Affected rows are set to `recheck` and carry the objection with
   its date. Otherwise a refuted answer sits there looking like one that passed.

## 8. "Withdrawn" is not "refuted", and "nothing found" is not "could not look"

Two distinctions that are the tool's actual currency.

**A finding whose legal basis has been superseded was not wrong — the source moved.** It stops being
served as an answer but stays readable and listed, with a date and a reason, and **the reason always
describes a movement, never a verdict**. Someone who quoted it three months ago has to be able to
trace what became of it. If it vanishes, "was wrong" and "is old" become indistinguishable.

**A query that cannot reach its store must throw, never return an empty list.** In the original, a
command reported "0 requests" when what had actually happened was missing credentials. "Nobody asked"
and "I could not look" are different sentences, and a command that pronounces them identically is
worthless. Every surface that can be unreachable says so visibly, above the list.

## 9. Further rules worth carrying over

- **A statement without evidence is never stored.** A gap in the database beats a sentence with no
  passage behind it — an unsupported entry looks authoritative next time round.
- **A plain-language summary is condensed from the finding, never from the corpus.** The condenser
  never sees the corpus and has no tools, so it can only summarise worse — it cannot assert something
  unresearched. That is a completely different error class from a wrong answer. **And numbers are
  checked in code, not requested in a prompt:** every figure in the summary must appear literally in
  the finding, or the summary is discarded. Cheapest effective guard against the only condensation
  error that would actually be expensive.
- **Freshness runs on a schedule and its exit code means something.** Fingerprint every mirror against
  the living source; anything that moved marks the findings resting on it, and that list *is* the work
  queue. Exit 1 means "something moved" and is deliberately a failure, because a failed unit is visible
  and a log line is not. And the run must persist its list somewhere durable — a run that detects and
  records nothing is the more expensive half of cosmetics.
- **Derived arithmetic is its own class of finding.** "€131 × 12 = €1,572 per year" appears in no
  passage and is correctly reported "not covered" — which looks like a bug. Name the class and report
  it as its own outcome rather than as a failure.
- **Log the question, never the asker.** What people actually type — especially what the corpus has
  *nothing* on — is the work queue for what to research next. No profile is not a sacrifice here; it
  is the property that makes the log safe to keep.
- **State what the tool cannot answer, by audience.** The original publishes a per-audience table
  ranging from about 80 % down to about 10 %, because a single overall number says nothing. Include
  the categories deliberately excluded and why — for us, clinical advice, which is a different product
  under a different regulatory regime. That boundary is a feature, not a shortfall.

## 10. Scope, anti-goals, open core

**In scope for v1:** a corpus loader with pluggable source adapters and mandatory per-document rank;
the corruption suite; stage 1 and stage 2; findings as a committed NDJSON artefact with
coordinate-plus-fingerprint references; the freshness check; a CLI; a minimal read-only web surface;
build-time assertions.

**Out of scope, in the README:** legal advice, approval or compliance verdicts; clinical or medical
guidance; automatic corpus discovery; any store of the texts users submit for checking; user profiles.

**Anti-goals:** no vector database in v1 — lexical search plus stable anchors first, and only add
embeddings when the corruption suite and the two stages are solid, since a fuzzy retriever over a
corrupted corpus is worse than no tool at all. No framework, no accounts, no telemetry.

**Open core:** free is the engine, the corruption suite, the CLI and the reference corpus. The
commercial layer — build toward it, do not build it — is curated corpora for regulated domains, hosted
freshness monitoring with alerts when a source moves under a published claim, and per-domain
adversarial readers. Keep corpus, engine and serving behind clean interfaces so a hosted version is a
different `serve`, not a fork.

## 11. House conventions

Python, `uv run python -m <module>`, Makefile as the source of truth. Standard library first; every
dependency justified in a line. SQLite, and the corpus database is a build artefact that never gets
hand-edited. Self-contained HTML: f-strings, `html.escape`, inline CSS, no Jinja. English throughout.
Tests measure **false-green**, not pass-through: a test suite for this tool is a set of sentences with
known answers, and the number that matters is how often it says "covered" when it should not.

## 12. Definition of done

1. `make corpus` builds from `sources/` **with no network access**, and aborts on an implausibly small
   corpus or zero findings — verify by deliberately truncating a source.
2. `make refresh` is the only command that touches the network, and it produces a commit.
3. `verbatim check <file>` emits one finding per sentence: literal passage, link, rank, or "not
   covered", with derived arithmetic reported as its own class.
4. `verbatim check --refute` runs stage 2, and a model answer outside the presented list becomes "not
   covered" — with a test that forces exactly that.
5. `verbatim check-extraction` runs the corruption suite; every documented class has a fixture that
   fails on a naive pipeline and passes on the correct one.
6. An amendment that shifts passage ordering leaves findings pointing at the right provisions —
   tested by inserting a paragraph and reloading.
7. `make fresh` marks every finding resting on a moved document and exits 1.
8. The README's first paragraph says this is a citation checker and not an approval, and the
   capability table says by audience what it cannot answer.

## 13. What to report back

The corruption classes you implemented and which real pipelines fail them. Your corpus's rank
distribution. False-green rate against your test set, with the set's size. Whether any existing tool
already keeps authority on the document rather than in the model. Every departure from this brief and
why. And the three things you would build next, ranked, with the argument rather than a list.
