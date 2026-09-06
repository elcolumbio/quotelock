# Landscape: who already does citation / claim checking

**Fetch date:** 2026-09-06  
**Scope:** systems that claim citations, attribution, claim substantiation, citators, or fact-checking — judged against *verbatim*'s architectural claim.

## verbatim's claim (the yardstick)

Authority is a **property of the document, assigned once at ingest**, never decided per query and never by the model. The model searches and quotes; it never grades. Output is a **citation checker**, not an approval: "this sentence is supported by that passage" (literal quote + link + rank), or "not covered". A draft cannot become law because it sounds convincing.

**Key question for every entry below:** *does the model get to decide how authoritative a source is?*

---

## Early answer (read this first)

**Nobody ships a general-purpose open citation checker that freezes document rank at ingest the way verbatim does.**

Closest architectural relatives, in order:

1. **TRACE** (proposed protocol, not a product) — freezes `source_authority` at ingest; model must not invent tiers from memory. Closest written match. Still uses models for *content confidence* (second axis), and it is adjudication/trust infrastructure, not a "supported / not covered" checker. Status: draft gist / reference architecture (v0.11, 2026-04). Licence: *unverified* (public gist; no package).
2. **Legal citators (Shepard's / KeyCite / BCite)** — treatment and "good law" status are properties of the *document* (editorial + subsequent-history graph), not LLM query-time grading. Different problem (precedential vitality), but the authority-on-the-document pattern is real and mature.
3. **Pharma / life-sciences claims libraries (Veeva PromoMats, Vodori, Lyriko)** — approved claims + human-validated reference anchors live in a library; AI suggests links but does not invent which references are allowable. Closest *commercial* cousin on "curated authority, not model vibes" — and they are **approval / MLR** systems, which verbatim explicitly is not.
4. Everything in RAG "citations" and attributed-QA eval — model cites, model (or another model) judges faithfulness; retrieval rank ≠ document authority. Wrong architecture for the claim.

If something already kept authority on the document properly as a *shipping open citation engine*, this survey would lead with it. It does not exist under that description as of this fetch date.

---

## Ranked by closeness to verbatim's architecture

| Rank | System | Closeness | Model decides authority? | Notes |
|------|--------|-----------|--------------------------|-------|
| 1 | TRACE | High (architecture) | **No** for source authority; **yes** for content confidence | Protocol draft, not a checker product |
| 2 | Shepard's / KeyCite / BCite | High (document-property pattern) | **No** (editorial + citator graph) | Good-law citator, not passage support |
| 3 | Veeva / Vodori / Lyriko claims libraries | Medium–high (curated refs) | **Mostly no** (human MLR); AI proposes links | Approval / compliance, not citation-only |
| 4 | Continuum "Secure RAG" source-quality-at-ingest | Medium | **No** if configured as metadata policy | Whitepaper architecture; product status *unverified* |
| 5 | transparent-confidence | Medium-low | **No** LLM in scoring math; authority tiers are config | Query-time scorecard over retrieval signals |
| 6 | Anthropic Citations API | Medium-low | N/A for authority; model chooses what to cite | Character-level spans from *provided* docs |
| 7 | verifiable-rag / ragground / Azure groundedness | Low–medium | Model or NLI judge grades *claims*, not docs | Faithfulness of answer ↔ context |
| 8 | LlamaIndex CitationQueryEngine, Haystack, RAGAS, TruLens | Low | Model synthesizes + often LLM-as-judge | Citations = retrieval UX / eval metrics |
| 9 | Persado Marketing Compliance AI | Low | Model scores regulatory risk of *copy* | Generation-time compliance, not corpus rank |
| 10 | ClaimBuster / Full Fact / Google Fact Check Tools / FEVER | Low | Models / humans judge *claim truth* vs world | Open-web / journalism fact-checking |

---

## 1. RAG libraries that claim citations

### LlamaIndex `CitationQueryEngine`

- **What it does:** Retrieves nodes, splits them into citation-sized chunks labeled `Source N`, prompts the LLM with citation QA/refine templates so the answer includes inline `[N]` markers. Source nodes are returned with the response.
- **Licence / pricing:** LlamaIndex core is open source (MIT — *unverified* against current LICENSE file at fetch; historically MIT). Cloud/enterprise offerings priced separately.
- **URLs:**  
  - https://developers.llamaindex.ai/python/examples/query_engine/citation_query_engine/  
  - https://developers.llamaindex.ai/python/examples/workflow/citation_query_engine/  
  - https://github.com/run-llama/llama_index/blob/main/llama-index-core/llama_index/core/query_engine/citation_query_engine.py  
- **Does the model decide authority?** **Yes, in practice.** Authority is whatever the retriever/reranker ranked high for *this query*. The model then chooses which labeled sources to cite. There is no ingest-time document rank that the model is forbidden to overturn. A draft chunk that embeds well can outrank a statute chunk that embeds poorly.
- **What goes wrong:** Citation markers look like provenance but encode retrieval luck + model preference. The UI implies "supported by law"; the pipeline means "supported by top-k similarity."

### Haystack (FaithfulnessEvaluator / proposed GroundednessChecker)

- **What it does:** Offline (and proposed runtime) claim splitting; an LLM checks whether each statement is inferable from retrieved contexts. Metrics and optional stripping of unsupported claims.
- **Licence / pricing:** Apache 2.0 (Haystack). Evaluator LLM calls are pay-as-you-go to the provider you configure.
- **URLs:**  
  - https://docs.haystack.deepset.ai/docs/next/faithfulnessevaluator  
  - https://github.com/deepset-ai/haystack/pull/11031  
- **Does the model decide authority?** **Yes for support verdicts** (LLM judge). Document authority is not a first-class ingest property; groundedness = "entailed by whatever was retrieved."
- **What goes wrong:** Faithfulness to a bad corpus still looks "grounded." The evaluator never asks whether the supporting passage is law, draft, or blog.

### Anthropic Citations API

- **What it does:** Developer passes source documents (PDF/text); API sentence-chunks them (or uses custom chunks); Claude returns answers with character-level citations into those sources. Marketed for summarization, Q&A, support.
- **Licence / pricing:** Commercial API; billed on token usage of source docs + generation (e.g. ~100-page doc order-of-magnitude cost discussed in press; exact rates change — check Anthropic pricing).
- **URLs:**  
  - https://claude.com/blog/introducing-citations-api  
  - https://techcrunch.com/2025/01/23/anthropics-new-citations-feature-aims-to-reduce-ai-errors/  
- **Does the model decide authority?** **Partially.** The *corpus boundary* is developer-controlled (only provided docs). Inside that set, the model decides which spans to cite. No document-rank ladder is enforced by the API.
- **What goes wrong:** Excellent span precision, still no distinction between a statute and a vendor whitepaper if both were uploaded. Precision of quote ≠ authority of document.

### Other RAG citation / grounding tooling

| Tool | What it does | Licence / pricing | Model decides authority? | URL |
|------|--------------|-------------------|--------------------------|-----|
| **ragground** | Deterministic + NLI hallucination guard; injects `[1]` citations; claim vs retrieved context | PyPI package; OSS (*licence unverified* at fetch) | No for authority (not in scope); **yes** for entailment thresholds | https://pypi.org/project/ragground/ |
| **verifiable-rag** (rag-rack / firish) | Sentence-level citations with char spans; NLI verify; calibrated refusal; HTML audit report | pip `verifiable-rag`; OSS (*licence unverified*) | No document ladder; **yes** NLI/LLM-judge faithfulness | https://github.com/firish/rag-rack |
| **Azure AI Content Safety — Groundedness detection** | Runtime check: is LLM text grounded in supplied sources? Optional correction via GPT | Azure paid (F0/S0); preview limits | Judge model / service grades *groundedness*, not doc rank | https://learn.microsoft.com/en-us/azure/ai-services/content-safety/quickstart-groundedness |
| **RAGAS / TruLens / DeepEval** | Offline faithfulness / groundedness / RAG triad metrics | OSS libraries; cost = judge LLM APIs | LLM-as-judge over answer↔context | https://atlan.com/know/llm-evaluation-frameworks-compared/ |
| **Perplexity Sonar** | Server-side retrieve + synthesize cited answer | Commercial API | Ranking + synthesis opaque; model/product decides what counts | (category survey) https://guptadeepak.com/research/web-search-apis-ai-agents-2026/ |
| **Google / Microsoft "grounding with search"** | Web-grounded answers with citations | Cloud product pricing | Search rank + model selection = de facto authority | https://webcite.co/blog/what-is-grounding-in-ai/ |

**Pattern:** RAG "citations" almost always mean *pointers into retrieved context*, not *document identity on a fixed authority scale*. Faithfulness tooling asks "did the answer stick to the context?", never "was the context allowed to speak as law?"

---

## 2. Attributed QA research and benchmarks

These measure whether generated statements are *attributable to identified sources* (AIS framework and descendants). They evaluate systems; they do not assign ingest-time document rank.

| Work | What it does | Access | Model decides authority? | URL |
|------|--------------|--------|--------------------------|-----|
| **AIS** (Rashkin et al.) | Framework: is a response attributable to identified sources? | Research | N/A (eval definition) | (cited widely; see ALCE / AttributionBench) |
| **ALCE** | Benchmark for LLM answers *with citations*; fluency, correctness, citation quality | Research / arXiv | Systems under test usually let retrieval + LLM choose cites | https://arxiv.org/pdf/2305.14627 |
| **AttributionBench** | Unified binary attribution eval across 7 datasets; shows even fine-tuned GPT-3.5 ~80% F1 | ACL 2024 | Evaluators are NLI or LLM judges — they grade *support*, not source hierarchy | https://aclanthology.org/2024.findings-acl.886.pdf |
| **CiteEval / CiteBench** | Principle-driven citation evaluation beyond NLI entailment; human-rated RAG citations | arXiv 2025 | Metrics may use GPT judges; still supportiveness, not ingest rank | https://arxiv.org/html/2506.01829 |
| **CAQA** | Complex attributed QA via KGs; benchmarks LLM attribution evaluators | ACL 2025 | Same: attribution categories, not document authority ladders | https://aclanthology.org/2025.acl-long.837/ |
| **LogicScore** | Completeness / conciseness / determinateness of attributed multi-hop answers | arXiv 2026 | Attribution precision can be high while logic fails — shows "cited" ≠ "sound" | https://arxiv.org/html/2601.15050v1 |
| **AutoAIS / AttriScore** | Automatic AIS-style metrics (NLI or LLM) | Research | Judge models score support | (see CiteEval tables) |

**What goes wrong if you treat these as the product:** A high AIS score on a draft bill as context still looks "attributable." Research correctly focuses on *support*; it leaves *authority* to the corpus designer — and most RAG demos never encode it.

---

## 3. Commercial claim-substantiation / copy-compliance

### Life sciences MLR / claims libraries

**Veeva PromoMats — Claims Management**

- **What it does:** Central Claims Library; each claim requires linked reference anchors before approval; Suggest Links / Auto Linking / Claims Harvesting; Claims Agent (announced for Aug 2026) identifies claims and proposes substantiation against the library before MLR.
- **Licence / pricing:** Enterprise SaaS (quote-based). *unverified* public list prices.
- **URLs:**  
  - https://www.veeva.com/products/veeva-promomats/claims-management/  
  - https://commercial.veevavault.help/en/gr/57379/  
  - https://www.veeva.com/medtech/resources/best-practices-for-implementing-a-cloud-based-claims-library-in-medtech/  
- **Does the model decide authority?** **No for what is "approved".** Humans (MLR lifecycle) approve claims and references. AI proposes matches against that library. Reference documents themselves are vault-classified; authority is organizational process, not per-query LLM grading.
- **Distance from verbatim:** Closest commercial cousin on curated evidence. But the product *is* approval / compliance (PromoMats, MLR), and claims can be auto-accepted on exact match. verbatim refuses to say "fine"; only "supported by this passage" or "not covered."

**Vodori**

- **What it does:** MLR workflow, claims and evidence management, AI pre-check; audit trails; 21 CFR Part 11 orientation.
- **Licence / pricing:** Enterprise SaaS. *unverified* pricing.
- **URL:** https://www.vodori.com/workflow-management  
- **Model decides authority?** Claims/evidence are independently approved and tracked; AI pre-check assists, does not replace the library. Same pattern as Veeva for the key question.

**Lyriko Content Studio**

- **What it does:** Brief → generate → MLR Pre-Check agents; mandatory "anchor texts" from scientific references before generation; claim–reference verification.
- **Licence / pricing:** Commercial. *unverified* pricing.
- **URL:** https://lyriko.ai/lyriko-content-studio/  
- **Model decides authority?** Anchors are user-validated; generation is constrained to selected references. AI proposes anchors; humans validate. Still an **approval pipeline**, not a citation-only checker.

**ZAIDYN Content MLR Accelerator (ZS)**

- **What it does:** Agentic pre-MLR checks, similarity, claim-to-reference validation in life-sciences workflows.
- **Licence / pricing:** Commercial / ZS. *unverified* pricing.
- **URL:** https://zaidyn.zs.com/products/zaidyn-content/medical-legal-regulatory-accelerator  
- **Model decides authority?** Agents "understand approved claims" — authority comes from approved claim sets + guidelines, not free model ranking. Still MLR acceleration.

### Financial services / marketing compliance

**Persado Marketing Compliance AI**

- **What it does:** Agentic analysis of marketing copy against 20+ frameworks (UDAAP, TILA, Reg Z, …); risk scoring; alternative compliant messaging; brand/performance scoring. Compliance validated *at generation*.
- **Licence / pricing:** Enterprise. *unverified* pricing.
- **URLs:**  
  - https://www.persado.com/company/press-releases/persado-debuts-marketing-compliance-agentic-ai-for-financial-services  
  - https://www.persado.com/landing/value/compliance  
- **Does the model decide authority?** **Wrong axis.** The model (and rule library) grades *whether the copy is compliant*, not which corpus document is authoritative. There is no public ingest-time document rank for a customer corpus in the marketing materials reviewed.
- **What goes wrong relative to verbatim:** This is an **approval / generation gate**. A system that says "Pass — claim substantiation" is exactly the product category verbatim refuses to be.

**Industry context (anchors / PromoMats-style substantiation beyond pharma):**  
https://intuitionlabs.ai/articles/automated-compliance-promomats-anchors — describes claim↔anchor linking spreading to medtech, consumer, financial disclosure use cases. Pattern: human-approved evidence libraries + automation of linking, not LLM-invented authority.

---

## 4. Legal citators

### Shepard's (Lexis), KeyCite (Westlaw), BCite (Bloomberg Law)

- **What it does:** For a case/statute/regulation, report subsequent history and citing treatment; color signals (e.g. red = no longer good for at least one point of law; yellow = caution). Depth-of-treatment and jurisdiction filters. Used to check whether authority is still good law.
- **Licence / pricing:** Commercial legal research subscriptions (Lexis, Westlaw, Bloomberg). Expensive institutional pricing; *exact figures unverified*.
- **URLs:**  
  - https://library.law.northwestern.edu/cases/updating  
  - https://lib.law.uw.edu/c.php?g=1238328&p=9062260  
  - https://researchguides.library.vanderbilt.edu/c.php?g=1419590&p=10523084  
- **Does the model decide authority?** **No.** Treatment is editorial analysis + citation network maintenance by the citator. Signals are **properties of the legal document** (updated as the corpus of citing decisions grows), not LLM opinions at query time. Lawyers are still told to read the underlying opinions — the flag is a document property, not a model grade of the user's memo.
- **Closeness to verbatim:** Highest among mature products for "authority lives on the document." Different job: *precedential vitality* vs *passage-level support for a sentence*. A KeyCite green document can still fail verbatim's "is this sentence in the text?" test; a red-flagged case can still be quoted accurately as historical.

**What goes wrong if confused with citation checking:** Citators answer "is this still good law?" verbatim answers "is this sentence supported by a held passage, and what rank does that document carry?" Merging them reintroduces approval language ("you may rely on this").

---

## 5. Fact-checking systems

| System | What it does | Licence / pricing | Model decides authority? | URL |
|--------|--------------|-------------------|--------------------------|-----|
| **ClaimBuster** | Spot check-worthy claims; match prior fact-checks; gather evidence from KBs/web | Academic / research system | Evidence search + heuristics; not ingest rank of a private corpus | https://vldb.org/pvldb/vol10/p1945-li.pdf |
| **Full Fact tools** | Media monitoring, checkworthiness, claim matching to published fact-checks; human journalists decide | Nonprofit tools for partners; not a general OSS citation engine | Humans decide verdicts; ML assists triage | https://fullfact.org/blog/2025/feb/how-ai-can-help-fact-checkers/ |
| **Google Fact Check Tools API** | Search ClaimReview corpus; manage markup | Google API (quota/ToS) | Returns *human* fact-check articles; does not assign your corpus ranks | https://developers.google.com/fact-check/tools/api/reference/rest |
| **ClaimReview (schema.org)** | Structured markup for fact-checks; Google Search rich results largely phased out (2025) but markup remains for machines | Open schema | Rating is the publisher's editorial judgment | https://www.poynter.org/fact-checking/2026/what-is-claimreview-fact-checking/ |
| **FEVER** (and descendants) | Benchmark: verify claims against Wikipedia evidence | Research dataset | Models trained to label Supported/Refuted/NEI vs Wikipedia — Wikipedia ≈ default authority | (canonical FEVER shared task; see FEVER literature) |
| **Veralon** | Claim vs multi-source web evidence; deterministic 0–100 scoring (pure math over components); domain reliability tables | GitHub project; *licence unverified* | Domain reliability is table-driven (closer), but open-web retrieval + scoring at claim time — not curated ingest rank | https://github.com/parteek1907/Veralon |

**What goes wrong:** Fact-checkers ask "is this true in the world?" verbatim asks "is this in *our* documents, verbatim?" Truth-oracles invite the model (or a web popularity contest) to pick authorities. That is the failure mode the ingest-rank rule exists to prevent.

---

## 6. Systems that put authority on the document (properly or almost)

### TRACE — Trust-Ranked Adjudicated Corpus Engine

- **What it does:** Protocol for freezing `source_authority` at ingest; separate `content_confidence` adjudicated later (NLI + gated LLM + triage); append-only evidence; contamination rule (answer inherits weakest chunk); runtime packs serve precomputed ratings and must not re-adjudicate authority at the edge.
- **Load-bearing rule (quoted sense):** freeze source authority at ingestion; LLMs may extract mandate *evidence* from fetched pages but must not invent tiers from memory; policy owner freezes the first character.
- **Licence / pricing:** Public gist / draft protocol (v0.11 Draft, author Timur Yusupov). No shipping package found. Future home mentioned as ACE-labs — *unverified* as implemented product.
- **URL:** https://gist.github.com/Co0olCat/07c23ed35b1686e926131b957331dbea  
- **Does the model decide authority?** **No for source authority (by design).** **Yes for content confidence** on hard cases (gated).
- **Say it plainly:** This is the closest *written* architecture to verbatim's claim. It is not a citation checker product; it is trust adjudication. verbatim can stay narrower (supported / not covered + fixed document rank on every finding) without adopting TRACE's second-axis LLM adjudication.

### Continuum Resources — Secure RAG whitepaper

- **What it does:** Argues source quality scores assigned **at ingestion** as metadata; retrieval blends similarity with provenance weighting; ACLs and classification at ingest.
- **Licence / pricing:** Whitepaper / consultancy. Product packaging *unverified*.
- **URL:** https://continuumresourcesllc.com/continuum-secure-rag-whitepaper.html  
- **Does the model decide authority?** **No if operators assign scores at ingest.** Ranking weight is a policy knob at retrieval — still not model grading of authority, but authority can be soft-weighted away by similarity (weaker than a hard rank ladder on findings).

### transparent-confidence

- **What it does:** Deterministic TypeScript scorecard at query time from retrieval, citation, freshness, optional authority tiers — no LLM in the scoring math.
- **Licence / pricing:** GitHub OSS (*exact licence unverified* at fetch; described zero-dependency).
- **URL:** https://github.com/emtcmca/transparent-confidence  
- **Does the model decide authority?** **No.** Authority tiers are config. But scoring is *query-time confidence of an answer*, not ingest-frozen rank printed on every finding, and it assumes you already have RAG signals.

### Pharma claims libraries (again)

Human MLR + approved reference anchors ≈ authority is not per-query model judgment. Closest **shipping commercial** pattern. Wrong product category (approval).

### Legal citators (again)

Document treatment as maintained property. Closest **mature institutional** pattern. Wrong task (good law).

---

## Who does it the wrong way (and what goes wrong)

| Wrong pattern | Who | Failure mode |
|---------------|-----|--------------|
| **Retriever similarity = authority** | Default LlamaIndex / LangChain / Haystack RAG | Draft bill with better embedding outranks statute; citation looks legal |
| **LLM cites whatever is in context** | CitationQueryEngine, Anthropic Citations (inside provided set), Perplexity-style synthesis | Fluent invent-then-attach; or accurate quote from wrong *kind* of document |
| **LLM-as-judge for faithfulness = safety** | RAGAS, TruLens, Haystack FaithfulnessEvaluator, Azure groundedness | "Grounded" in junk corpus; no document ladder; approval-shaped scores |
| **Model grades claim truth vs the web** | ClaimBuster-class, many fact-check prototypes, Veralon-style open retrieval | Authority becomes domain popularity / model prior; merges contract terms with statutes |
| **Compliance Pass/Fail on copy** | Persado-class, MLR agents when treated as "legal OK" | System says the sentence is fine; verbatim must only say it is *supported* or *not covered* |
| **One scalar "trust score"** | Collapsed authority+confidence products | Launders a low-authority source that happens to agree with a high-authority one |

The concrete harm verbatim names: *"the insurer pays a €95 flat rate"* (contract, provable) vs *"the statute provides for €95"* (invented). A per-query authority-weighing model eventually merges them. Ingest-time document rank makes that merge a type error.

---

## Gap analysis

| verbatim requirement | Exists today? | Gap |
|----------------------|---------------|-----|
| Citation checker, not approval | Partial (research evals; Anthropic spans; NLI verifiers) | Almost all products drift into Pass/Fail or "trust score" |
| Authority = document property at ingest | **TRACE (spec)**; citators (different task); claims libraries (approval); Continuum (whitepaper) | No OSS checker that *requires* a rank before ingest and prints it on every finding |
| Model searches and quotes only | Anthropic Citations / careful RAG can quote | Rarely *forbidden* from grading; prompts are soft |
| Verbatim passage + stable link | Legal web corpora; some RAG span citers | Extraction fidelity breaks the promise (separate EXTRACTION.md) |
| "Not covered" default | Abstention in verifiable-rag / calibrated refusal | Usually soft "I don't know" prompt, not hard default |
| Open-source, bring-your-own corpus | RAG stacks yes; trust protocols mostly specs | No reference engine combining all of the above |
| Hard scale: statute > regulation > draft > contract > own paper | Claims libraries have approved/not; citators have flags | Few expose a *corpus-defined ordinal rank* that cannot be numeric-confused with drafts |

**Bottom line for builders:** The gap is not "nobody thought about citations." The gap is **separating support-checking from authority-grading, freezing the latter at ingest, and refusing approval language.** TRACE wrote the authority half as a protocol. Legal citators and pharma claims libraries prove institutions already refuse to let models invent authority — in other product shapes. verbatim's niche is the open, domain-agnostic **citation checker** that combines those instincts without becoming an MLR or citator product.

---

## Closest tools — short summary

| Closest | Why | Already document-rank-at-ingest? |
|---------|-----|----------------------------------|
| **TRACE** | Freezes source authority at ingest; model must not invent tiers | **Yes (by spec)** — not a shipping checker |
| **Shepard's / KeyCite** | Treatment is a document property | **Yes (editorial)** — different problem |
| **Veeva / Vodori / Lyriko** | Approved claims + human reference anchors | **Yes for allowed refs** — approval systems |
| **Anthropic Citations** | Character-level quotes from provided docs | **No** rank ladder |
| **verifiable-rag / ragground / Azure groundedness** | Claim↔context verification | **No** |
| **LlamaIndex CitationQueryEngine** | Inline `[N]` citations | **No** |
| **Persado** | Regulated copy compliance | **No** (grades copy) |
| **Full Fact / ClaimBuster / Fact Check API** | Journalism fact-check assist | **No** |

**Does anyone already do document-rank-at-ingest correctly for this problem?**  
As a **shipping open citation checker**: **no** (as of 2026-09-06).  
As a **written protocol**: **TRACE — yes for source authority**.  
As **institutional practice in adjacent markets**: **legal citators and pharma claims libraries — yes, in different product categories**.

