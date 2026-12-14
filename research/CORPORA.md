# Verbatim corpus research

**Fetch date:** 2026-09-06  
**Companion:** [`corpora.json`](./corpora.json)  
**Method:** Primary legal/source pages via WebSearch/WebFetch; facts without a URL are marked `unverified`.

## What verbatim needs

| Criterion | Pass means |
|-----------|------------|
| Machine-readable | Structured XML/JSON/API (not HTML/PDF only) |
| Stable anchor per citable unit | Durable HTTP URI (or equivalent) for the unit users cite — e.g. `https://www.gesetze-im-internet.de/sgb_11/__45.html` |
| Redistribution of derived works | Explicit licence permitting redistribute/adapt; field `may_redistribute` |
| Last-amended / version history | Stamps or timelines so a corpus does not silently lie after amendments |

---

## Recommendation (reference implementation)

### Best 2–3 fits

1. **`de-gii` — Gesetze im Internet** ([gesetze-im-internet.de](https://www.gesetze-im-internet.de/))  
   - Section HTML anchors matching verbatim’s motivating example; XML + DTD; TOC `gii-toc.xml`; free Weiterverwendung; UrhG §5.  
   - **Stand** on each act ([Hinweise](https://www.gesetze-im-internet.de/hinweise.html)).  
   - Ideal DE reference implementation.

2. **`uk-legislation` — legislation.gov.uk** ([URI scheme](https://www.legislation.gov.uk/developer/uris), [data docs](https://legislation.github.io/data-documentation/))  
   - Best-in-class: identifier / document / representation URIs; `/section/N/data.xml`; dated versions; [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).  
   - Website *is* the API. Strong template for multi-jurisdiction design.

3. **`at-ris` — Austrian RIS** ([API](https://data.bka.gv.at/ris/api/v2.6), [ELI register](https://eur-lex.europa.eu/eli-register/austria.html), [OGD FAQ](https://ris.bka.gv.at/RisInfo/OGD-FAQ.pdf))  
   - Keyless REST; ELI with **section** (`…/P13/NOR…`); CC BY 4.0; history feed.  
   - Closest ELI peer to DE/UK for statute sections.

**Honourable near-ties:** `us-ecfr` (section URLs + keyless versioner API + amendment UI), `eu-eurlex-cellar` (ELI subdivisions + SPARQL + Decision 2011/833/EU), `ca-justice-laws` (WebXML `@lastAmendedDate` + OGL-Canada; HTML less one-URL-per-section).

### Look good but fail the stable-anchor test (or redistribution)

| Source | Looks good | Fails because |
|--------|------------|---------------|
| **US Code via govinfo alone** | Bulk USLM XML, public domain | No first-class per-section HTTP/API like DE/UK; title packages must be parsed |
| **Fedlex (CH)** | SPARQL, ELI metadata, version graph | [Art. 49 PublV](https://www.fedlex.admin.ch/de/broadcasters): no content change; **weiterverbreiten only in refined form for a fee** → `may_redistribute: false` for free FOSS packs; article URI details less clear than DE/UK |
| **CanLII** | Metadata API, stable doc URLs | Account; full-text bulk redistribution not assumable → `may_redistribute: false` |
| **NICE syndication** | Structured guidance API | Licence agreement, no alteration, fees outside UK → not open redistribute |
| **WHO ICD-11** | Entity URIs + API | [CC BY-ND 3.0 IGO](https://icd.who.int/en/docs/icd11-license.pdf) — no adaptations |
| **ISO** | Famous standards IDs | Commercial; not open machine-readable redistributable text |
| **AU FRL (partial)** | Keyless API, CC BY 4.0, point-in-time | Stable **document** FRLI IDs yes; **section** public URL scheme is API-centric, not ELI-style paths (usable, but weaker “anchor scheme” story) |
| **RII (DE case law)** | XML TOC + free reuse | Citable unit = whole decision (`doknr`); no statute-like paragraph anchors |

---

## Jurisdiction assessments

### DE — Gesetze im Internet

| Field | Finding | Source |
|-------|---------|--------|
| Format | HTML, PDF, EPUB, **XML** (DTD `gii-norm.dtd`) | [Hinweise §6](https://www.gesetze-im-internet.de/hinweise.html) |
| Anchor | `https://www.gesetze-im-internet.de/{abbr}/__{n}.html` (verified `…/sgb_11/__45.html` → HTTP 200) | Live check 2026-09-06; deep links allowed [Hinweise §7](https://www.gesetze-im-internet.de/hinweise.html) |
| Bulk vs API | Bulk via [gii-toc.xml](https://www.gesetze-im-internet.de/gii-toc.xml) + per-act `xml.zip`; no REST API | Hinweise §6 |
| Update cadence | Continuously consolidated; Aktualitätendienst / RSS for new BGBl I | [Homepage](https://www.gesetze-im-internet.de/) |
| Last-amended | **Stand** on each act (Stammgesetz / last Änderungsgesetz) | Hinweise §3 |
| Licence | Free use/reuse of German texts; UrhG §5 amtliche Werke | [Homepage](https://www.gesetze-im-internet.de/); [§ 5 UrhG](https://www.gesetze-im-internet.de/urhg/__5.html) |
| `may_redistribute` | **true** | Quote: „zur freien Nutzung und Weiterverwendung“ |

### DE — Rechtsprechung im Internet

| Field | Finding | Source |
|-------|---------|--------|
| Format | HTML, PDF, **XML** (`rii-dok.dtd`) | [Hinweise](http://www.rechtsprechung-im-internet.de/jportal/portal/page/bsjrsprod.psml?cmsuri=%2Ftechnik%2Fde%2Fhilfe_1%2Fbsjrshinweise.jsp&riinav=4) |
| Anchor | Per-decision ZIP/XML + `doknr` / ECLI; TOC [rii-toc.xml](https://www.rechtsprechung-im-internet.de/rii-toc.xml) | Same |
| Bulk vs API | TOC-driven bulk fetch; no formal public API | Same |
| Update | Daily | [GovData](https://www.govdata.de/suche/daten/rechtsprechung-im-internet) |
| Last-amended | TOC includes last-change date | Portal Hinweise |
| Licence | Free use/reuse | GovData: „zur freien Nutzung und Weiterverwendung“ |
| `may_redistribute` | **true** | GovData |

### EU — EUR-Lex / CELLAR

| Field | Finding | Source |
|-------|---------|--------|
| Format | OJ/XML/XHTML/PDF; RDF; SPARQL results | [CELLAR](https://op.europa.eu/en/web/cellar/cellar-data/metadata/knowledge-graph) |
| Anchor | ELI `http://data.europa.eu/eli/{typedoc}/{year}/{n}/oj` + subdivisions `…/art_1/par_2/oj` | [ELI PO page](https://eur-lex.europa.eu/eli-register/eu_publications_office.html); [linking help](https://eur-lex.europa.eu/content/help/data-reuse/linking.html) |
| Bulk vs API | SPARQL `https://publications.europa.eu/webapi/rdf/sparql`; CELLAR REST; optional EUR-Lex webservice (account) | CELLAR docs; [legal notice](https://eur-lex.europa.eu/content/legal-notice/legal-notice.html) |
| Version history | OJ fixed; consolidated ELI with start-date; CDM amendment links | ELI register |
| Licence | Decision **2011/833/EU** reuse; editorial/CC BY 4.0; metadata CC0 | [Legal notice](https://eur-lex.europa.eu/content/legal-notice/legal-notice.html) |
| `may_redistribute` | **true** (with attribution; watch third-party carve-outs) | Same |

### UK — legislation.gov.uk

| Field | Finding | Source |
|-------|---------|--------|
| Format | XML, HTML, RDF, Atom, PDF | [Data reuse docs](https://legislation.github.io/data-documentation/) |
| Anchor | `/ukpga/{year}/{n}/section/{s}` + `/data.xml`; id URIs under `/id/…` | [URIs](https://www.legislation.gov.uk/developer/uris) (verified section XML 200) |
| Bulk vs API | Website-as-API; lists via `/data.feed`; no separate key | Same |
| Version history | `enacted` / dated `YYYY-MM-DD` / `prospective` / extent / authority | URIs page |
| Licence | **OGL v3.0** | URIs page footer; [OGL text](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) |
| `may_redistribute` | **true** | „copy, publish, distribute… adapt… commercially“ |

### US — US Code / eCFR / govinfo

| Corpus | Format | Anchor | Bulk/API | Versions | Licence / redistribute |
|--------|--------|--------|----------|----------|------------------------|
| **US Code** | USLM XML bulk | Title packages; section IDs *inside* XML; HTML via OLRC | [bulkdata/USCODE](https://www.govinfo.gov/bulkdata/USCODE/); [api.govinfo.gov](https://api.govinfo.gov/) (key) | Annual/release tree | U.S. gov works / public domain practice → **true** (avoid seals) |
| **eCFR** | XML, JSON, HTML | `https://www.ecfr.gov/current/title-21/section-11.10` (verified) | [govinfo ECFR bulk](https://www.govinfo.gov/bulkdata/ECFR/); keyless [ecfr.gov/api](https://www.ecfr.gov/api/) | Versioner by date; “last amended” on HTML | Same → **true**; unofficial |
| **govinfo** | Multi-collection | Package/granule IDs | Bulk + API | Collection update feeds | Same → **true** |

**US pick for verbatim:** prefer **eCFR** for regulation citations; treat USC as bulk-parse until a clearer official section API exists.

### AT — RIS

| Field | Finding | Source |
|-------|---------|--------|
| Format | JSON API, XML/HTML/PDF exports | [OGD page](https://rism.bka.gv.at/UI/Ogd.aspx) |
| Anchor | ELI e.g. `https://ris.bka.gv.at/eli/bgbl/1991/51/P13/NOR40205604` | [EUR-Lex ELI Austria](https://eur-lex.europa.eu/eli-register/austria.html) |
| Bulk vs API | Keyless REST `https://data.bka.gv.at/ris/api/v2.6` + history | OGD FAQ PDF |
| Version history | History queries; Fassung metadata | OGD FAQ |
| Licence | **CC BY 4.0** | [OGD-FAQ.pdf](https://ris.bka.gv.at/RisInfo/OGD-FAQ.pdf) |
| `may_redistribute` | **true** (attribution) | Same |

### CH — Fedlex

| Field | Finding | Source |
|-------|---------|--------|
| Format | RDF/SPARQL; HTML/PDF/DOCX/XML texts | [data.fedlex.ch intro](https://fedlex.data.admin.ch/en-CH/home/intro); [broadcasters](https://www.fedlex.admin.ch/de/broadcasters) |
| Anchor | ELI permanent URIs for resources | Intro / naming convention |
| Bulk vs API | SPARQL `https://fedlex.data.admin.ch/sparqlendpoint` | [LINDAS Fedlex](https://lindas.admin.ch/data-usage/fedlex/) |
| Version history | Consolidation history in knowledge graph; UI version compare | Intro |
| Licence | Publikationsverordnung Art. 49: no content change; disclaimer; **weiterverbreiten nur in veredelter Form gegen Entgelt** | [broadcasters](https://www.fedlex.admin.ch/de/broadcasters) |
| `may_redistribute` | **false** (for free open redistribution of derived packs) | Art. 49(1)(h) |

### CA — Justice Laws (+ CanLII note)

| Field | Finding | Source |
|-------|---------|--------|
| Format | Consolidated **XML** (+ WebXML attributes) | [open.canada.ca WebXML](https://open.canada.ca/data/en/dataset/2f4bb174-b2e7-4fb2-a7a1-a313507acbc6); [Legis.xml](https://laws-lois.justice.gc.ca/eng/XML/Legis.xml) |
| Anchor | Act codes + HTML pages; fragment ids / section `lastAmendedDate` in WebXML; not DE-style one HTML file per section | Same |
| Bulk vs API | Bulk XML / FTP PITXML; no official search API | open.canada.ca |
| Version history | Consolidation + section lastAmendedDate + HistoricalNote | WebXML dataset description |
| Licence | **Open Government Licence – Canada** | [OGL-Canada](https://open.canada.ca/en/open-government-licence-canada) |
| `may_redistribute` | **true** | „Copy, modify, publish… distribute“ |

CanLII: metadata API with key; do **not** treat as redistributable full-text corpus (`may_redistribute: false`).

### AU — Federal Register of Legislation

| Field | Finding | Source |
|-------|---------|--------|
| Format | JSON API + HTML/PDF/DOC/ePub | [Data share](https://www.legislation.gov.au/help-and-resources/using-the-legislation-register/data-share-and-reuse) |
| Anchor | FRLI IDs `https://www.legislation.gov.au/{id}/latest`; no ELI | Same; community tooling notes |
| Bulk vs API | Keyless REST `https://api.prod.legislation.gov.au/v1/` (Swagger documented) | Data share page |
| Version history | Point-in-time compilations / as-at | API ecosystem |
| Licence | **CC BY 4.0** with prescribed attribution strings | [Terms](https://www.legislation.gov.au/terms-of-use) |
| `may_redistribute` | **true** | Terms |

### IE — eISB

| Field | Finding | Source |
|-------|---------|--------|
| Format | HTML, Act **XML**, PDF | [Open data](https://www.irishstatutebook.ie/eli/open-data.html) |
| Anchor | ELI including sections, e.g. `…/eli/2018/act/7/section/1/enacted/en/html` (verified) | Live fetch; [ELI schema PDF](https://www.irishstatutebook.ie/pdf/ELI_URI_schema.pdf) |
| Bulk vs API | No bulk TOC/API found — construct ELI URIs | Open data page |
| Version history | Amendment tracking; Revised Acts separate | eISB site |
| Licence | Oireachtas Open Data PSI (incorporates **CC BY 4.0**) | Open data page |
| `may_redistribute` | **true** | Same |

---

## Beyond law (strong candidates screened)

| Corpus | Machine-readable? | Stable units? | Redistribute derived? | Verdict |
|--------|-------------------|---------------|----------------------|---------|
| **NICE** guidance API | Yes (licensed syndication) | Guidance IDs | **No** — licence, no alter | Reject for open packs |
| **WHO ICD-11** | Yes (ICD-API) | Entity URIs | **No** — CC BY-ND | Reject for adaptations |
| **ISO** | No free open full text | Document numbers only | **No** | Reject |

No standards/clinical registry cleared all three gates on this pass.

---

## Implementation sketch (if building the first connector)

1. Start with **`de-gii`**: parse `gii-toc.xml` → download XML zips → map `//norm` / section structure → emit citation keys that round-trip to `…/{abbr}/__{n}.html`.  
2. Parallel gold standard: **`uk-legislation`** section `/data.xml` + dated URIs (tests versioning UX).  
3. ELI path: **`at-ris`** or **`eu-eurlex-cellar`** for cross-border identifier design.  
4. Skip Fedlex/NICE/ICD/ISO for redistributable reference corpora until counsel clears Art. 49 / ND / commercial terms.

---

## Gaps / unverified

- Exact Fedlex public **article** URI template wording (ELI resources confirmed; article path details partially obscured in tool output).  
- Complete official English quote of govinfo “policies” page beyond U.S. government-works practice.  
- CanLII full ToS clause on bulk full-text (treated conservatively as non-redistributable).  
- Whether every Irish Act exposes section ELI for *revised* as well as *enacted* text.  
- gii-toc.xml returned HTTP 500 on one fetch attempt 2026-09-06; pattern still documented on Hinweise — retry before assuming outage.

