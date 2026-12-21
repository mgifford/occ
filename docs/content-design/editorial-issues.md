# Editorial issues from the Phase 0 audit

Status: **Phase 0 audit**, 2026-12-19. This report separates verified findings,
historical observations, editorial recommendations, technical proposals and open
questions. A recommendation here is not an approved content change.

The small factual corrections are recorded separately in
[confirmed-corrections.md](confirmed-corrections.md). Baseline and structural
measurements are in [baseline.md](baseline.md) and
[usability-baseline.md](usability-baseline.md).

## 1. Verified terminology issue: WHO SMART Guidelines

**Finding.** Before this change, the generated building-blocks, community and
WHO-alignment pages expanded WHO SMART Guidelines as “Substitutable Medical
Applications, Reusable Technologies (SMART) Guidelines” (with slight wording
variants). This was the SMART on FHIR expansion applied to a different WHO program.
The WHO expansion is **Standards-based, Machine-readable, Adaptive,
Requirements-based and Testable**. The primary source is [WHO SMART
Guidelines](https://www.who.int/teams/digital-health-and-innovation/smart-guidelines/).

**Cause.** `data/glossary.json` had only the generic `SMART` entry (the SMART on FHIR
sense). `tools/glossary.py` expanded the first bare `SMART` on every page without
checking whether it belonged to “SMART Guidelines”. Fixing the generated HTML would
have left the same bug in every future build.

**Correction applied.**

- Added a distinct `smart-guidelines` glossary entry and kept the existing `smart`
  entry and `#smart` anchor for the SMART on FHIR sense.
- Added a `do_not_expand_before: ["Guidelines"]` guard to the generic `SMART` entry
  and support for that guard in `tools/glossary.py`.
- Changed the two canonical phrases “WHO SMART assets” and “SMART guideline content”
  to the precise WHO program name so the result is consistent in context.
- Rebuilt the site, added regression assertions in
  `tests/evidence/test_content_preservation.py`, and retained the existing `#smart`
  glossary anchor and the glossary page.

This is a vocabulary and generation fix, not a patch of three generated files.

## 2. Verified licensing inconsistency: G14

**Finding.** Gap G14 said “seven records” and listed seven software IDs. The current
`data/software.json` has **16** records whose `licensing.classification` is
`unknown`. The other nine were added to the catalogue on 2026-12-15 and were not
reflected in G14.

**History.** G14 began with a broader unknown-license list, then was narrowed to
seven on 2026-12-05 and documented in
[`docs/software/licence-backlog.md`](../software/licence-backlog.md). Its seven-item
scope was accurate for that original backlog. It stopped being accurate after the
new records were added. It was a stale denominator, not a deliberate exclusion of
the later records.

**Correction applied.** G14 now names all 16, lists all 16 software IDs, and
`docs/software/licence-backlog.md` has a dated row for each. The backlog now explains
the seven-to-sixteen history. `tools/validate_catalogue.py` derives the expected
membership and count from `data/software.json`, so another new unknown cannot leave
the gap silently stale.

**Limit at that time.** The correction was only about the count and references. It did **not**
assign a license to any record. At the 2026-12-19 snapshot all 16 remained `unknown` and outside the
verified open-source filter (57 open-source, 5 source-available, 3 open-core, 16 unknown).
On 2026-12-21 the OpenCR repository LICENSE was verified as MIT; the current total is 58
open-source and 15 unknown. See the [licence backlog](../software/licence-backlog.md).

## 3. Verified stale experiment statements

### 3.1 openEHR on SQL

The Sandbox page said OCC had not executed the upstream `ehrsql` CLI, its Docker
examples, PostgreSQL or DuckDB. That became false after the bounded
2026-12-15 execution recorded in
[`demo/its-sql-experiment/README.md`](../../demo/its-sql-experiment/README.md) and
the [openEHR on SQL research note](../research/openehr-on-sql.md).

The page now states the actual narrow result: a pinned `ehrsql` 0.1.0 DuckDB run
compiled the upstream Blood Pressure template into a 3-table ODCS contract, passed
88/88 checks, rejected an invalid position value with 87/88, and exported one
composition in dry-run mode. PostgreSQL, a live CDR commit, clinical fidelity and
other templates remain untested. The separate synthetic migration experiment is
still clearly distinguished from the upstream tool.

### 3.2 openEHR standards assessment

One governance record said no authorization experiment had been run “before this
work”. The synthetic authorization-continuity experiment now exists, though it
tests only a local policy model and does not exercise openEHR access control. The
record now says that explicitly. The synthetic result is not presented as
openEHR conformance or interoperability evidence.

### 3.3 Formal assessments

`data/assessments.json` has five proposed test plans and no executed result.
Two documentation statements in `docs/data-format.md` still called the collection
empty. They now say that five proposed, not-tested plans exist and no OCC assessment
has been executed. The formal assessment collection and the synthetic experiments
remain separate.

## 4. Modern experiment evidence is not reflected in enough public entry points

These are verified statements about the current generated pages. They are editorial
gaps, not failures of the experiments.

| Evidence activity | Latest verified position | Public discoverability at baseline |
| --- | --- | --- |
| EHRbase + DHIS2 demonstrator | 2026-12-04; EHRbase half executed, DHIS2 half not executed | The home evidence paragraph mentions a limited EHRbase flow; `sandbox.html` and adoption material contain related context. DHIS2 remains untested. |
| Synthetic legacy migration | 2026-12-15; 17 records with explicit accepted, transformed, rejected, quarantined and unsupported outcomes | Linked from `adoption.html` and `sandbox.html`; not described in the home evidence summary. |
| Authorization continuity | 2026-12-16; 20 requests, 3 allowed, 17 denied and 15/15 negative cases passed | Has a dedicated `sandbox.html#authorization-experiment` section and is referenced from research/assurance context. It is absent from the short home evidence paragraph. |
| Bounded upstream ITS-SQL run | 2026-12-15; DuckDB only, 88/88 positive checks and 87/88 negative control | The corrected `sandbox.html#openehr-on-sql` section and the research note contain it. It is absent from the home summary. |
| ANC blood-pressure synthetic check | 2026-12-19; synthetic fixture check, not a population estimate | No generated public page currently contains the words “ANC” or “antenatal”. It is in README and `demo/anc-pilot/`. |
| ANC EHRbase preflight | 2026-12-19; passed on 6 EHRs, 5 compositions, 5 rows over 3 EHRs with a derived vital-signs template | No generated public page currently surfaces it. It is in README, the demo and handovers. |
| Five assessment plans | All proposed-test / not-tested | `assurance.html` states that no formal assessment has been executed. This remains accurate. |

**Distinctions that must stay explicit.** A synthetic experiment tests a bounded
mapping, fixture, policy model or plumbing path. A formal assessment needs an
agreed method, scope, version, result and limitations. Neither is automatically
clinical validation, WHO conformance, production readiness or independent
verification. The ANC preflight is a plumbing pass on a derived vital-signs
template, not the proposed ANC-specific template and not a cohort-correct
ANC.IND.7 result.

**Editorial recommendation (not done in Phase 0).** Plan a short evidence-status
update in the next content phase: add one conservative link from the introductory
evidence paragraph to the current synthetic evidence register, and make each
experiment's scope and limit available without requiring the reader to find
`README.md`. Do not promote a synthetic result in the process.

## 5. Terminology and acronym audit

The first-use expansion machinery works as designed for many terms, but an expanded
acronym is not always an understandable explanation. The table records the first
main-content occurrence in the introductory/reference pages reviewed. “No
expansion” is not automatically a defect for a proper product name; the opportunity
is to give the purpose first.

| Term | First encounter | What is there now | Opportunity for later review |
| --- | --- | --- | --- |
| EHR | [Home](../../index.html#what-makes-care-feel-fragmented) | Expanded as “Electronic health record (EHR)”; no explanation of the record or the current-system decision. | Say what an existing EHR does for a care team, then the acronym, before asking leaders to keep it. |
| openEHR | [Home](../../index.html#four-freedoms-one-goal) | Used as the clinical information foundation without expansion or a plain description. | Explain “the governed clinical record and its meaning” before the standard name; keep ADR 0001 as the architecture authority. |
| FHIR | [Home](../../index.html#your-care-should-not-fragment-because-the-software-does) | Full name expanded in the hero diagram; “exchange” appears nearby. | Introduce the idea of a shared exchange/API standard before the full acronym; do not make the expansion a definition by itself. |
| SNOMED CT | [Home](../../index.html#your-care-should-not-fragment-because-the-software-does) | Expanded as “Systematized Nomenclature of Medicine Clinical Terms”; “terminology” is not explained. | Explain clinical terminology and licensed content before the name, especially on procurement and software pages. |
| DPI-H | [Home](../../index.html#who-reference-architecture) | Expanded as “Digital Public Infrastructure for Health (DPI-H)” in a sentence with WHO/ITU. | Define “digital public infrastructure” in plain language before the programme name; preserve the joint WHO/ITU attribution. |
| GovStack | [Home](../../index.html#explore-the-proposed-ecosystem) | Named as an inspiration; its card later gives a one-line description. | Move the short “what it provides” phrase ahead of the name at first use. No expansion is expected for a proper name. |
| DPG | [Adoption](../../adoption.html#further-procurement-resources) | “Digital Public Good (DPG) and maturity” heading; DPG Standard link follows. | Explain that this is a third-party recognition route, distinct from open-source licensing and clinical suitability. Some later pages do explain this. |
| MCP | [Home](../../index.html#six-commitments) | “Model Context Protocol (MCP) tools”; the practical role of a read-only API for an AI agent is not paraphrased there. | Say “a way for an AI tool to request selected public records” before the protocol name; the index later links the read-only server. |
| AQL | [Architecture](../../architecture.html#architecture-at-a-glance) and journey pages | Expanded as “Archetype Query Language (AQL)” and linked to the glossary. | Add a short “a way to ask structured questions across clinical data” explanation before the formal name. |
| Clinical data repository | [Adoption](../../adoption.html#data-first) | “Clinical data repository (CDR)” is expanded but not defined in context. | Explain the repository as the governed store of the longitudinal record before abbreviation; the openEHR architecture already provides the basis. |
| Clinical modeling | [Adoption](../../adoption.html#transition) | The term appears in a list of separate decisions; meaning is left to architecture and models sections. | Introduce “defining shared clinical concepts and constraints before applications” before “clinical modeling”, and use US spelling consistently in new copy. |
| Interoperability | [Home](../../index.html#your-care-should-not-fragment-because-the-software-does), as “interoperable” | Used as an assumed concept; the architecture later gives structural/semantic detail. | Give one sentence that information can be exchanged and understood across systems before the long term. |
| Federation | [Home](../../index.html#six-commitments) | “Federation, not uniformity” is followed by an explanation: national services and independent institutions participate without pooling all records. | This is a useful model: keep the plain explanation beside the term. |
| Authorization | [Home](../../index.html#four-freedoms-one-goal) | Used as a condition for information access; the dynamic authorization model appears on the architecture page. | Say “who may use which information, for what purpose and for how long” before the label; keep consent, identity and authorization distinct. |
| Strangler Fig | [Adoption](../../adoption.html#strangler-fig-overview) | Introduced in a descriptive heading and followed by “retain what works; replace only bounded capabilities”; linked to Martin Fowler. | Continue to say “incremental replacement of selected capabilities” before the metaphor. Do not imply full legacy retirement. |

The glossary remains the context-specific definition source. It currently records
both the SMART on FHIR and WHO SMART Guidelines senses. An automated first-use
expansion should not be treated as a plain-language explanation or as a substitute
for the glossary.

## 6. Evidence status and limitations

- The 14 research records preserve source access, verification dates, review status,
  limitations, counterevidence and review notes separately. The current page states
  that source access and a citation match do not approve an interpretation.
- The five formal assessments say `not-tested`. No assessment result is claimed.
- The synthetic experiments preserve `synthetic_only`, their fixture/provenance
  limits and their not-demonstrated lists in their evidence files. The new inventory
  records those locations without copying the evidence into a new database.
- Software records with unknown licensing retain their limitations and remain
  outside verified open-source filters. The G14 correction does not change a
  classification.
- No evidence qualification was removed by the Phase 0 corrections. The preservation
  test compares baseline qualification strings against the current output.

**Recommendation.** In a later phase, review whether every synthetic experiment has
a public, linked evidence-status record with a stable URL. The current material
exists but is unevenly discoverable. Do not introduce a second evidence taxonomy;
use the existing assessment, research and gap models.

## 7. Publication and revision dates

**Verified current state.**

- The site says “Draft v0.3 · 4 December 2026” in the shared footer. This is a
  document-version label, repeated on every page.
- The knowledge manifest exposes a data snapshot date (`2026-12-19`) and data
  fingerprint. Software health cards also show a snapshot-generated date.
- Research records distinguish an original `published` date, an optional `updated`
  date for a later source revision, `verified_at` for a documented source check and
  `review_status`/`review_note`. These are not the same event.
- Software records have `review.reviewed_at`; in the current data it is populated
  even when `review.status` is `pending`, so it must not be read as approval.
- There is no generated `dateModified` or global “last updated” value. That avoids
  an automatic label becoming a false freshness claim, but it also leaves the last
  meaningful editorial revision and the date of independent review unclear for
  many pages.

**Recommendation.** Keep the version and data snapshot labels distinct. Do not add
a generic “last updated” badge that fires on every build. If dates are exposed on
pages later, label the event explicitly: document version, data snapshot, source
verification, editorial review or independent assessment. Any review due date needs
an owner and a policy, not a fabricated value.

## 8. Attribution and relationship language

Attribution of the WHO/ITU draft is materially consistent in the reviewed sources.
`data/who-dpi-h-sources.json` names the **World Health Organization and
International Telecommunication Union** as joint publishers, says the executive
summary and online folio identify the guidance as developed jointly by WHO and ITU,
and instructs readers to cite both. The public page says the draft is a WHO/ITU
product, not an OCC standard, and states that OCC is independent and that the
references imply no endorsement.

The page also preserves the distinction between inspiration, alignment and
adoption: conversations informed OCC according to its creator; the mapping is
OCC's interpretation of a draft; component mappings are candidate relationships; no
WHO adoption, approval or conformance is claimed. The online folio is recorded
separately from the Draft V1.0 PDF, and its edition is not assigned to it.

**Editorial recommendation.** “WHO DPI-H” appears in navigation and headings as a
short label. Use “WHO/ITU DPI-H” at first use in any new copy so the joint
authorship travels with the name. Do not treat this shorthand as a factual
misattribution in the current page, because the body and source register make the
joint attribution clear.

## 9. Accessibility and sustainability statements need human input

[`ACCESSIBILITY.md`](../../ACCESSIBILITY.md) is still a generic starter: it begins
with a prompt, contains TODOs for conformance status, scope, testing, known limits
and reporting, and ends with format instructions. [`SUSTAINABILITY.md`](../../SUSTAINABILITY.md)
also retains TODOs for ownership, limitations and AI disclosure. These do not
describe the project as clearly as the README and existing test docs do.

This Phase 0 work deliberately did not invent contacts, a conformance status,
measurements or an owner. The existing accessibility README statements and the
automated suite remain the evidence. **Open question:** who owns and can approve
completed accessibility and sustainability statements, and which manual results
are available to cite? A completed statement must not claim WCAG conformance from
the automated axe suite.

## 10. Historical counts in the roadmap

[`docs/roadmap.md`](../roadmap.md) is a long-lived progress record. Its status
paragraph still includes counts from earlier snapshots (for example 47 software
records, 19 MCP tools / 15 resources and 61 evidence tests). The current inventory
counts 82 software records, 22 tools and 20 resources, and the evidence suite is
larger after this change. Other dated progress entries are correctly historical.

This was recorded rather than broadly rewriting the roadmap. **Recommendation:**
when the roadmap is next reviewed, label the summary as a dated snapshot or point
its current count statements to `docs/content-design/content-inventory.json`. Do
not treat the roadmap as the current count source in the meantime.

## 11. Questions for human decisions

1. Which of the terminology introductions in section 5 should be changed first,
   and who has the clinical/procurement/plain-language authority to approve them?
2. Should the public sitemap surface a compact synthetic-evidence register, and if
   so which existing owner owns its status fields?
3. Who can complete and approve `ACCESSIBILITY.md` and `SUSTAINABILITY.md` without
   inventing evaluation results or contacts?
4. What page-level editorial review date and reviewer identity can be recorded
   publicly? What review scope and cadence should apply?
5. Should G14's affected-block list be reviewed separately from its count and
   software references? This phase kept the existing broad block scope and fixed
   only the software membership/count, because changing the block scope is an
   editorial decision.
6. Which later-phase proposal should be chosen after this baseline is reviewed?
