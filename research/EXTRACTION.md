# Silent corruption in document extraction

**Fetch date:** 2026-09-06  
**Project:** `verbatim` — verbatim citation checker; extraction layer is where the promise breaks  
**Scope:** Whether extracted text still *says what the document said* (fidelity), not layout beauty and not “did any text come out”.

Every claim below carries a URL where possible. Items marked **`unverified`** were not independently confirmed beyond secondary reports or project briefs.

---

## 1. What “fidelity” means here

For `verbatim`, extraction succeeds only if:

1. Normative numbers, defined terms, and amending commands remain the same strings the source used.
2. Failures that look fluent and citeable are treated as worse than crashes — they produce **literal quotations with working links that misstate the source**.
3. Aggregate scores (char similarity, CER/WER, “table F1”, OmniDocBench-style layout metrics) are **not** the target metric.

The seed cases that motivate the suite (from the project brief; primary corpus is private):

- XML list marker fused into a German number: `<DT>1.</DT>` + `347 Euro` → **`1.347 Euro`** (plausible thousands separator). Reported impact: 279 paragraphs / 135 sections.
- Length threshold (≥60 chars) discarded 672 blocks, including **48 amending clauses** and 112/113 section headings — short normative text shorter than footers.
- Three hyphenation cases that look identical at a line break; four table reconstructions that all read fluently while falsifying content.

---

## 2. Does a public fidelity suite exist?

### Verdict

**No public suite tests the fidelity definition above for the corruption classes that matter to `verbatim`.**

Nearby public benchmarks exist. They are useful relatives, not substitutes. Building **`verbatim-suite`** remains the highest-value shippable piece of this project.

### Nearby suites (what they actually measure)

| Suite | URL | What it tests | Why it is not verbatim-fidelity |
| --- | --- | --- | --- |
| **olmOCR-bench** (AllenAI) | https://github.com/allenai/olmocr/tree/main/olmocr/bench · https://huggingface.co/datasets/allenai/olmOCR-bench | ~1,403 PDF pages, ~7,010 binary unit tests: text present/absent, reading order, table neighbor relations, math | Closest *shape* (pass/fail facts). Oriented to OCR survival and layout hygiene (e.g. header absence), not silent falsification of normative legal/HTML XML text, list-marker fusion, amending-clause deletion, or the hyphen triad. |
| **DocFailBench** | https://github.com/Travor278/DocFailBench | Failure-oriented PDF→Markdown assertions (table cell, reading order, caption binding, …); Chinese / CN–EN focus | Failure-mode unit tests are the right methodology. Corpus and classes do not cover legal XML marker fusion, length-threshold deletion of short normative clauses, or German locale number traps. |
| **ExtractBench** | https://arxiv.org/abs/2602.12247 · https://github.com/ContextualAI/extract-bench | PDF→JSON structured field extraction under large schemas | Schema/field correctness for enterprise extraction, not free-text “does the sentence still say X”. |
| **Semantic Integrity Failures in Document-to-LLM Supply Chains** | https://arxiv.org/abs/2606.15020 | 25 adversarial PDF render/extract gaps (ToUnicode, ActualText, hidden text, reading-order splits, font-decoding) across 16 stacks / 7 LLM APIs | Critical for *security* / split-view PDFs. Different threat model from accidental silent corruption of honest documents. |
| **PureDocBench** | https://arxiv.org/html/2605.07492 | Source-traceable parsing across clean/degraded/real settings; text/table/formula/reading-order metrics | Parsing quality benchmark; notes some failures stay silent under aggregate Avg3 — still not the verbatim class set. |
| **OmniDocBench** (referenced widely, e.g. PureDocBench §) | (see PureDocBench related-work) | De-facto layout/structure parsing benchmark | Layout / structure quality, not silent normative falsification. |
| **doccrush/document-parser-benchmark** | https://github.com/doccrush/document-parser-benchmark | Char similarity, word recall, scanned-table behaviour across Docling/Marker/MinerU/… | Explicitly about RAG silent failures, but metrics are aggregate “text came out / resembles gold”, not per-class fidelity assertions. |
| **CALL Awards Phase I** (Stanford Legal Informatics Lab; secondary reports) | https://legalpdf.io/blog/what-the-2026-call-awards-mean-for-legal-pdf-recognition.php | Legal PDF *layout gates* (party block, glyph uniformity, TOC anchors, section density) | Gatekeeping whether a PDF is safe to automate — not whether extracted Euro amounts or amending commands survived. |
| **PQ PDF / V–AP research** (vendor research pages) | https://pqpdf.com/pdf-ai-ingestion.php · https://pqpdf.com/ai-document-integrity.php | Parser disagreement, value-vs-appearance divergence | Integrity / dual-view detection; not a reusable open suite for the verbatim classes. Treat corpus numbers as vendor-reported (`unverified` beyond the pages). |
| **semantic-pdf-diff** | https://github.com/eraydin/semantic-pdf-diff | Semantic diffs for digitally generated PDFs | Diff tooling, not a fidelity corpus of corruption classes. |
| **Hernæs 2019 (Freiburg)** | https://ad-publications.informatik.uni-freiburg.de/theses/Bachelor_Mari_Hernaes_2019.pdf | Soft-break vs compound hyphen dehyphenation ML study | Academic treatment of one class (hyphen keep/drop). Not a multi-class public suite; English-centric; no suspended-hyphen / legal XML cases. |

**Plain statement:** published work knows that extraction lies silently. Public *unit-test corpora* for the specific falsifications that break a verbatim citator (fused enumeration markers, short-clause deletion, hyphen triad, fluent table lies) were **not found** as of 2026-09-06.

---

## 3. Corruption classes

### 3.1 From the brief (document + test)

#### C1 — List / enumeration markers fused into numbers

**Mechanism.** Structural counters (`<DT>1.</DT>`, Akoma Ntoso `<num>`, HTML list markers, PDF bullet glyphs) concatenated into the following token without a text-flow boundary.

**Canonical incident (project brief; primary evidence private).**  
`<DT>1.</DT><DD>…347 Euro…</DD>` → extracted “**1.347 Euro**”. In German locale, `.` is the thousands separator, so the artefact is a *plausible wrong number*, not garbage. Same pattern reportedly produced “**2,2.599 Euro**”-style fusions. Affected scale reported in brief: 279 paragraphs across 135 sections.

**Why repair-after-the-fact fails.** One paragraph can contain both artefact `1.805` and genuine `1 319`; after join they are indistinguishable. Separator must be decided at parse time (invert the rule: everything except an allow-list of inline markup is a text-flow boundary).

**Related public signals.**

- Laws.Africa Akoma Ntoso guidance: extract text nodes while excluding `a:num` / headings / remarks via XPath — precisely because numbers are structural, not prose: https://developers.laws.africa/tutorials/module-3-text-extraction-for-search-and-analysis/basics-of-text-extraction
- Dedoc law structure types keep numeration (`"1."`, `"1)"`) in separate nodes from `raw_text`: https://dedoc.readthedocs.io/en/v2.2.3/structure_types/law.html
- AKN4UN warns against HTML-style auto-numbered lists for amendable legal text: https://unsceb-hlcm.github.io/part1/index-54.html

#### C2 — Length / boilerplate thresholds deleting short amending clauses

**Mechanism.** Pipelines drop “noise” with min-length, header/footer repetition, or furniture filters. In draft bills, the amending command *is* the normative text and is often shorter than footers.

**Canonical incident (project brief).**  
`43. § 45 Absatz 1 Satz 3 und 4 wird gestrichen.` (~47 chars) discarded by a 60-char minimum. 672 blocks dropped; 48 amending commands; 112/113 section headings. Consequences: anonymous section blocks; rationale indistinguishable from normative text.

**Related public signals.**

- Docling: headers/footers as furniture; removal depends on layout model; complex headers miss: https://github.com/docling-project/docling/issues/2037
- Marker (Datalab): default header/footer filtering removed substantive content; later optional disable (v1.8.0): https://github.com/datalab-to/marker/issues/779
- Commercial/blog benchmarks treat “header/footer removal accuracy” as a positive metric (e.g. https://www.ertas.ai/blog/pdf-parsing-accuracy-benchmark-docling-unstructured) — which is exactly the inverted incentive for amending clauses.
- Legal PDF prep literature uses occurrence thresholds to strip headers/footers: https://doi.org/10.5121/csit.2022.120102

#### C3 — Hyphenation triad (three cases that look identical)

At a line end, `-` / U+00AD can mean three different things:

| Case | Example (brief) | Correct action | Failure mode |
| --- | --- | --- | --- |
| Soft break | `Absiche-\nrung` | Join, **drop** hyphen | Splits token; search/quote miss |
| Real compound | `Online-\nKurse` | Join, **keep** hyphen | `OnlineKurse` or `Online Kurse` — central term unfindable |
| Suspended / hanging hyphen | `An-\nund Zugehörige` | Keep hyphen **and** space | Joins into nonsense or drops hanging hyphen |

**Published analysis.**

- Hernæs 2019: soft-break vs compound keep/drop is inherently ambiguous without gold; vocabulary heuristics trade recall types: https://ad-publications.informatik.uni-freiburg.de/theses/Bachelor_Mari_Hernaes_2019.pdf
- PDF soft hyphen U+00AD left inside tokens breaks citation extractors (`100 F.­2d 123`): https://github.com/medelman17/eyecite-ts/issues/676 · fix https://github.com/medelman17/eyecite-ts/pull/790
- Production dehyphenators document soft vs hard rules (e.g. xberg / spoor-core sources): https://docs.rs/xberg-pdf-oxide/latest/src/xberg_pdf_oxide/converters/text_post_processor.rs.html · https://docs.rs/crate/spoor-core/latest/source/src/parse/pdf_dehyphen.rs
- Wikipedia: soft vs hard vs suspended hyphen: https://en.wikipedia.org/wiki/Hyphen

**Implication for verbatim:** store **unsmoothed** text alongside any “readable” normalisation. Literal comparison must never depend on a single reading.

#### C4 — Tables: four fluent falsifications

From the brief (all produced fluent text):

1. **Wrong column edges** — guessed gutters migrate words across columns.  
2. **Header detection deleting rows** — line-width / furniture heuristic deleted two rows (13 passages instead of 18).  
3. **Sequential column reading merges authors** — extractor emits columns top-to-bottom sequentially; two authors’ lines become one paragraph belonging to nobody.  
4. **Joining lines with a space** — `Online-` + `Pflegekurs` → `"Online- Pflegekurs"`, unfindable.

**Public corroboration.**

- pdfplumber reads multi-column in stream / naive L→R T→B order; interleaving is expected: https://github.com/jsvine/pdfplumber/issues/296
- Column-aware fixes scramble **author grids** on title pages if gated poorly: https://blog.jztan.com/multi-column-pdf-reading-order/
- Merged cells / wrong attribution in multi-column tables: https://dev.to/hannune/why-merged-cells-break-table-extraction-from-multi-column-pdfs-2bfp
- Docling: multi-page tables hallucinate / duplicate columns (no cross-page merge): https://github.com/docling-project/docling/issues/2790
- Marker dense tables merge columns; Docling VLM can hallucinate numeric cells: https://codecut.ai/docling-vs-marker-vs-llamaparse/
- Apache Tika: does **not** compute table cell/row boundaries; `sortByPosition` can fix some PDFs and **interleave columns** on others: https://tika.apache.org/3.2.3/api/org/apache/tika/parser/pdf/PDFParser.html

**Fix direction from brief:** measured column corridors; row assignment by **vertical position**, never document order alone.

---

### 3.2 Additional classes found in survey

#### C5 — Multi-column reading-order interleave (body text)

Same root cause as C4.3 without tables: left/right lines interleaved into grammatical nonsense that RAG indexes as truth.  
Refs: https://pdfmux.com/blog/multi-column-pdf-extraction-python/ · https://blog.jztan.com/multi-column-pdf-reading-order/ · Semantic Integrity EG16/EG17 reading-order splits https://arxiv.org/abs/2606.15020

#### C6 — Soft hyphen / page-break markers mid-token

U+00AD and dash-fenced page numbers mid-citation (`Smith, 100\n— 14 —\nF.2d 123`) silently break extractors and quote matchers.  
https://github.com/medelman17/eyecite-ts/issues/676

#### C7 — Aggressive de-duplication of overlapping glyphs

Tika/PDFBox `suppressDuplicateOverlappingText` can remove *non*-duplicate characters (PDFBOX-1155 cited in Tika docs).  
https://tika.apache.org/3.2.3/api/org/apache/tika/parser/pdf/PDFParser.html

#### C8 — Space / word-boundary reconstruction errors

PDFs often omit spaces; insert-space heuristics merge or split tokens (`COVID19` vs `C O V I D`). Related to C3/C4.4.  
See word-boundary research notes: https://git.ardenone.com/jedarden/pdftract/src/commit/8d6a1a07df142ea4c491e5c40038706282bf666b/docs/research/word-boundary-reconstruction.md (`unverified` depth — secondary fetch of research note).

#### C9 — Render/extract (V/AP) divergence & font ToUnicode

Honest-looking pages; extractors return different Unicode via `/ToUnicode`, `/ActualText`, Type3/CID fallbacks. Adversarial catalog: https://arxiv.org/abs/2606.15020. Accidental TeX Type3 without ToUnicode is common in academic PDFs (same paper’s scanner study).

#### C10 — Scholarly metadata merge (GROBID)

Author↔affiliation linking heuristics merge wrong institutions / invent surnames from org names.  
https://github.com/grobidOrg/grobid/issues/970 · https://github.com/grobidOrg/grobid/issues/451  
GROBID FAQ: Markdown/JSON projections from TEI are lossy; footnotes/refs weaker: https://grobid.readthedocs.io/en/latest/Frequently-asked-questions/

#### C11 — Hallucinated table cells under VLM / structure models

Numeric repetition, invented headers — fluent and wrong.  
https://codecut.ai/docling-vs-marker-vs-llamaparse/ · https://github.com/docling-project/docling/issues/2790

#### C12 — Legal XML/HTML unit boundary loss

Flattening nested points/subparagraphs or dropping `num`/`heading` semantics loses amend targets even when characters survive.  
EUR-Lex unit parsers / AKN guidance: https://github.com/Kymylyy/eurlex-unit-parser · https://developers.laws.africa/tutorials/module-3-text-extraction-for-search-and-analysis/basics-of-text-extraction

---

## 4. Tool survey — known fidelity failure modes

| Tool / family | Role | Known fidelity failures (with URLs) |
| --- | --- | --- |
| **Apache Tika** (+ PDFBox) | General ingest | No table structure; `sortByPosition` column interleave; overlapping-text suppression can drop real chars; space estimation heuristics. https://tika.apache.org/3.2.3/api/org/apache/tika/parser/pdf/PDFParser.html |
| **pdfplumber / pdfminer.six** | Layout-aware PDF text | Stream order ≠ reading order; multi-column interleave. https://github.com/jsvine/pdfplumber/issues/296 |
| **Tabula / Camelot** | Table lattice/stream | Borderless & merged-cell mis-attribution; still geometry guessing. (Tabula referenced by Tika docs; merged-cell analysis https://dev.to/hannune/why-merged-cells-break-table-extraction-from-multi-column-pdfs-2bfp) |
| **Unstructured** | Broad format → elements | Trails Docling on tables in third-party benches; still exposes several Semantic Integrity gaps in text mode. https://www.ertas.ai/blog/pdf-parsing-accuracy-benchmark-docling-unstructured · https://arxiv.org/abs/2606.15020 Table II |
| **Docling** | AI document conversion | Strong tables on single page; **hallucinates / duplicates** cross-page tables; furniture filtering can drop or retain wrongly; exposed on many EG canaries. https://github.com/docling-project/docling/issues/2790 · https://arxiv.org/abs/2606.15020 |
| **marker** (Datalab) | PDF→MD/JSON | Fast; merges dense numeric columns; default header/footer strip can delete content. https://codecut.ai/docling-vs-marker-vs-llamaparse/ · https://github.com/datalab-to/marker/issues/779 |
| **GROBID** | Scholarly TEI | Author/affiliation merge; weak on non-standard layouts / line numbers; Markdown projection lossy. https://github.com/grobidOrg/grobid/issues/970 · https://grobid.readthedocs.io/en/latest/Frequently-asked-questions/ |
| **Legal XML pipelines** (AKN, EUR-Lex HTML, gesetze-im-internet–style) | Structured law | Marker-fusion (C1) and short-clause filters (C2) are the silent killers; correct pattern is keep `num` out of prose and never length-filter normative leaves. https://developers.laws.africa/tutorials/module-3-text-extraction-for-search-and-analysis/basics-of-text-extraction |
| **Column / reading-order tools** | Post-extract reorder | Fix columns, break author grids if ungated; aggregate metrics hide local author-order failures. https://blog.jztan.com/multi-column-pdf-reading-order/ · https://github.com/78488393929/pdf_reading_order |

Cascading stacks (e.g. GROBID → docling → marker → pymupdf) document per-tier strengths/weaknesses but still lack fidelity unit tests: https://github.com/The-Metascience-Observatory/pdf4llm/blob/main/README.md

---

## 5. Implications for `verbatim-suite` design

1. **Ship the suite first.** No public substitute covers C1–C4. olmOCR-bench / DocFailBench validate the *assertion-style* approach; copy the methodology, not the corpus.

2. **One case = one corruption class assertion.** Each fixture must assert the *specific* falsification (e.g. “must not contain `1.347`”; “must contain amending clause verbatim”; “must keep hyphen in `Online-Kurse`”; “must keep space after suspended `An-`”). “Some text came out” is not a pass.

3. **Prefer synthetic + redacted minimal fixtures** with gold source XML/HTML/PDF and expected extract. Private German care-law incidents become **templates**, not redistributed corpus.

4. **Locales that make artefacts plausible.** At least `de-DE` (`.` thousands) and `en` (`,` thousands); optionally `fr`/`es` spacing. Locale is part of the oracle.

5. **Dual storage contract.** Assertions should check *raw* and *normalised* views separately (hyphen triad). A corpus that promises verbatim **may not “improve” source typos or broken numbering**.

6. **Negative tests for filters.** Cases where short normative lines must survive any min-length / furniture / header heuristic.

7. **Table cases with independent oracles.** Known cell values + author lines with vertical positions; assert against fluent wrong merges.

8. **CLI shape (from build brief).** `verbatim check-extraction <pipeline>` — runnable against third-party extractors. Contributing a case should be the obvious first PR.

9. **Do not conflate with adversarial split-view.** Optionally *link* to Semantic Integrity EG catalog as a related suite; keep accidental vs adversarial corpora separate so scores stay interpretable.

10. **Metrics.** Report per-class pass rates, never a single average that drowns author-grid or one-clause failures (lesson from multi-column blog + Hernæs trade-off analysis).

---

## 6. Report answers (for parent / README)

### Does a public fidelity suite exist?

**No** — not for silent falsification of what the document *said* under the classes that break a verbatim citator. Closest relatives: **olmOCR-bench** (binary OCR/layout facts), **DocFailBench** (failure assertions, different domain), **arXiv:2606.15020** (adversarial render/extract integrity). None replaces `verbatim-suite`.

### Top 5 corruption classes to test

1. **Enumeration / list-marker fusion into numbers** (esp. German `1.` + `347` → `1.347`) — C1  
2. **Length / furniture filters deleting short amending clauses & headings** — C2  
3. **Hyphenation triad** (soft break vs compound vs suspended) — C3  
4. **Table fluent falsifications** (wrong columns; header-deleted rows; sequential author merge; space-joined compounds) — C4  
5. **Multi-column reading-order interleave** (body text and author grids) — C5  

Honourable additions for a second tier: soft-hyphen mid-token (C6), VLM table hallucination (C11), legal `num`/unit boundary loss (C12).

---

## 7. Sources index (fetched 2026-09-06)

- Project briefs: `/workspace/verbatim/briefs/README-seed.md`, `PROMPT-1-research.md`, `PROMPT-2-build.md`
- https://github.com/allenai/olmocr/tree/main/olmocr/bench
- https://huggingface.co/datasets/allenai/olmOCR-bench
- https://github.com/Travor278/DocFailBench
- https://arxiv.org/abs/2602.12247 · https://github.com/ContextualAI/extract-bench
- https://arxiv.org/abs/2606.15020
- https://arxiv.org/html/2605.07492
- https://github.com/doccrush/document-parser-benchmark
- https://ad-publications.informatik.uni-freiburg.de/theses/Bachelor_Mari_Hernaes_2019.pdf
- https://github.com/medelman17/eyecite-ts/issues/676
- https://tika.apache.org/3.2.3/api/org/apache/tika/parser/pdf/PDFParser.html
- https://github.com/jsvine/pdfplumber/issues/296
- https://blog.jztan.com/multi-column-pdf-reading-order/
- https://github.com/docling-project/docling/issues/2790
- https://github.com/datalab-to/marker/issues/779
- https://codecut.ai/docling-vs-marker-vs-llamaparse/
- https://www.ertas.ai/blog/pdf-parsing-accuracy-benchmark-docling-unstructured
- https://github.com/grobidOrg/grobid/issues/970
- https://grobid.readthedocs.io/en/latest/Frequently-asked-questions/
- https://developers.laws.africa/tutorials/module-3-text-extraction-for-search-and-analysis/basics-of-text-extraction
- https://dedoc.readthedocs.io/en/v2.2.3/structure_types/law.html
- https://pqpdf.com/pdf-ai-ingestion.php
- https://legalpdf.io/blog/what-the-2026-call-awards-mean-for-legal-pdf-recognition.php
