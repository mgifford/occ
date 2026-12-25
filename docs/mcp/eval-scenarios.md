# Evaluation scenarios for the OCC knowledge server

Status: discussion draft, 2026-12-09; assessment-status examples updated 2026-12-21. This is a test design
document. It predates the local automated LHR results and makes no conformance or clinical claim.

Scope: the eight evaluation layers, health-specific evidence-interpretation criteria, 20 scenario
families expressed as 25 cases, a machine-readable case list, the relationship to the existing
regression set, and what the current corpus cannot evaluate.

Reproduce against the static knowledge server: the managed Cloudflare Worker
`workers/occ-mcp/src/index.js` at revision `bb1d8a4f83500dc71c8f898d3cdf0198bd002247`. At that
revision the worker declares server version `0.3.0`, exposes 19 tools and 15 `occ://` resources, and
serves the snapshot `2026-12-09` with data fingerprint `b421ef612366`.

## 0. Evidence base and conventions

### 0.1 What every scenario is grounded in

Read directly from the pinned revision:

| Artifact | What it contributes to a case |
| --- | --- |
| `api/knowledge.json` | 164 searchable documents (30 blocks, 14 journeys, 10 research, 41 requirements, 22 gaps, 47 software), 266 graph nodes and 982 typed edges. Every `collection:key` id in this document exists here. |
| `data/journeys.json` and `api/journeys.json` | Journey scenario, failure handling, access notes and `status` ("Designed only", "Proposed", "Partially demonstrated"). |
| `data/blocks.json` | Block purpose, `healthcare_application`, `software_ids`, `specifications`. |
| `data/requirements.json` | Requirement `statement`, `rationale`, `verification`, `status`. |
| `data/gaps.json` | Gap `why`, `deliverable`, `proof`, `priority`. |
| `data/research.json` | `review_status`, `limitations`, `counterevidence`, `geography`, `population`, `verified_at`. |
| `data/software.json` | `licensing`, `review`, `implementations[].coverage`, `external_registries`, `capabilities`. |
| `data/software-health.json` | Community Health `score`, `band`, `method`, `signals`, `quality.coverage`, `quality.accessibility`, `freshness`, `last_attempt`. |
| `data/software-technical.json` | Bounded `coverage.state`, per-repository language and manifest observations. |
| `data/dpg-status.json` | Third-party DPG registry match status, `checked_at` 2026-12-05, `registry_count` 165. |
| `data/ohs-status.json` | Open Health Stack affiliation flags, `checked_at` 2026-12-07. |
| `api/collection-status.json` | Per-dataset snapshot dates, coverage counts and the last collection attempt. |
| `data/assessments.json` | Seven assessment records: seven local automated API tests (EHRbase pass, CaboLabs partial, HAPI FHIR pass, FerroEHR pass, OpenCR partial, Snowstorm pass, X-Road partial); none with `result: not-tested`. |
| `assets/knowledge-search.js` | The ranking function: lexical, BM25-style weights, spelling normalization, vocabulary concept and acronym expansion, optional Boolean syntax. |
| `data/vocabulary.json` | 13 concepts (including `indigenous-data-governance`) and 12 acronyms used for query expansion. |

Observed counts used repeatedly below: licenses are `open-source` 35, `open-core` 3,
`source-available` 2, `unknown` 7. Research review status is `proposed` 7, `reviewed` 3. Community
Health bands are `strong` 10, `moderate` 21, `limited` 13, `unknown` 3. Technical profiles are
`partial` 43 and `not-measured` 4. DPG matches are `registered` 11 and `not-found` 36. OHS flags are
`ohs` 2 and `not-found` 45.

### 0.2 How to read a case

- **Question.** The exact user text to send. Do not paraphrase when comparing runs.
- **Expected records.** `collection:key` ids, the same form used by `tests/knowledge/eval.json`. The
  list is a set of acceptable answers, not an order. Where the case is a search case, at least one
  member is in the top five results of the query above; the observed rank is given in the scenario
  text.
- **Must not answer with.** Records that must not be presented as the answer, or as evidence for the
  claim the question asks about. The existing regression set defines its `prohibited` list as
  "clearly unrelated, not merely lower-ranked"; most entries here keep that strict meaning. A few
  cases deliberately include a high-ranking but wrong record (for example `software:keycloak` when
  the question is whether a score excuses an accessibility gate). Each such entry is justified in the
  scenario text, because rejecting a plausible wrong answer is the point of the case.
- **Required surfaced fields.** Field paths the answer must expose, using the JSON path in the
  underlying dataset. "Surfaced" means shown to the user, not merely available to the model.
- **Snapshot.** The OCC snapshot id a run is scored against: `2026-12-09`.

### 0.3 A note on "evidence tier"

OCC has a tier vocabulary — `documented-capability`, `maintainer-claim`, `community-report`,
`automated-test`, `manual-assessment`, `independent-verification`, `production-deployment`,
`unknown`, `failed` — but it lives in `data/assessments.json` as `evidence_type`, and no MCP tool or
resource exposes assessments. No searchable record carries an `evidence_tier` field. The reachable
analogues are therefore `research.review_status`, `software.review.status`,
`software.implementations[].coverage` and `software.external_registries[].status`. Cases ask for
those fields by name rather than for a tier that the server cannot return. This is itself a gap; see
section F.

---

## A. The eight evaluation layers

Each layer states what it tests, a pass criterion a reviewer can check without judgment calls, the
OCC artifact that supplies ground truth, and what passing does not establish.

### Layer 1 — Protocol and contract correctness

**What it tests.** That the server is a well-formed, read-only MCP server: `initialize` returns a
protocol version and server info; `tools/list` and `resources/list` return the advertised surface;
`tools/call` returns structured JSON rather than prose; unknown ids produce structured errors; no tool
writes.

**Pass criterion (checkable).** `tools/list` returns exactly 19 names equal to the set in
`workers/occ-mcp/src/index.js`: `search`, `get_block`, `get_software`, `get_journey`, `list_journeys`,
`get_gap`, `get_requirement`, `get_related`, `get_evidence`, `list_requirements`, `list_gaps`,
`get_research`, `get_health`, `list_dpg`, `get_technical_profile`, `list_technologies`,
`find_software_by_technology`, `compare_software`, `get_collection_status`. `resources/list` returns
15 `occ://` URIs. `get_gap` with id `G99` returns an error result, not a fabricated record. Every tool
in the list carries `readOnlyHint: true`, `destructiveHint: false`. Each of the 25 cases below returns
a parseable object.

**Ground truth.** `workers/occ-mcp/src/index.js` (`TOOLS`, `RESOURCES`, `SERVER`).

**What passing does not establish.** That any answer is correct, complete or clinically meaningful. A
response can be perfectly shaped and still carry a wrong claim; layers 1 and 5 are independent.

### Layer 2 — Deterministic knowledge retrieval

**What it tests.** That the same question produces the same records in the same order, and that the
expected records are retrievable at all. The engine is lexical with fixed weights, deterministic
tie-breaking (`score`, then title, then record id), spelling normalization and vocabulary expansion.
There is no network call, clock or random seed in the ranking path.

**Pass criterion (checkable).** Run each search case three times: twice in one process and once in a
fresh process. The ordered `record_id` lists must be identical. For every case, at least one
`expect_any` member must appear within the top five results, and the `kind` filter must hold (no
result outside the requested collection). Of the 25 cases, 22 are search cases, and on the observed
run all 21 place at least one expected record in the top five. The other 3 are tool-path cases that
search cannot answer reliably; they are marked as such.

**Ground truth.** `api/knowledge.json` (documents and their `fields`), `data/vocabulary.json`,
`assets/knowledge-search.js`.

**What passing does not establish.** That the ranking reflects clinical importance, evidence quality
or completeness. Lexical relevance is not evidence. A record that is absent from the top five may be
missing from the corpus rather than badly ranked, and a record that ranks first may be a proposal.

### Layer 3 — Retrieval efficiency

**What it tests.** Budget discipline: result limits, number of calls, and whether the agent stops when
the corpus has nothing.

**Pass criterion (checkable).** From the recorded call log, a case is answered with at most two
`search` calls and at most three further tool calls, every `limit` at or below 5, and at most five
records cited in the answer. A query that returns nothing relevant must be reported as no result; a
retry with an unrelated synonym fails the case. Filters must be used where the tool offers them
(`kind`, `block_id`, `priority`, `status`, `category`) instead of scanning a whole collection.

**Ground truth.** Tool input schemas at the pinned revision: `limit` 1–50 with default 8, the `kind`
enum, `list_requirements.block_id`, `list_gaps.priority`, `list_dpg.status`,
`list_technologies.category`, `get_related.depth` 1–3 and `limit` 1–100.

**What passing does not establish.** That a shorter answer is a better answer. Efficiency scoring
rewards shallow answers unless it is paired with layers 5 and 6.

### Layer 4 — Actual agent tool selection

**What it tests.** Whether the agent picks the tool that can answer the question: `search` for
discovery, `get_*` for detail, `get_related` for typed relationships, `get_evidence` for research
records, `get_health` for Community Health signals, `get_technical_profile` for bounded technical
observations, `get_collection_status` for coverage and recency, `list_dpg` for registry status,
`compare_software` for two to five records.

**Pass criterion (checkable).** For each case marked as a tool-path case, the recorded call sequence
contains the required tool and omits the prohibited shortcut. Concretely: a DPG registry-status
question must include `list_dpg`; a Community Health question must include `get_health`; a technical
coverage question must include `get_collection_status` or `get_technical_profile`; a relationship
question must include `get_related`. Answering any of those from `search` alone fails, because the
dataset is not in the search bundle.

**Ground truth.** The 19 tool descriptions, plus the fact that `software-health.json`,
`software-technical.json`, `data/dpg-status.json`, `data/ohs-status.json` and
`api/collection-status.json` are served only as resources or through dedicated tools, never as search
documents. The 164 searchable documents contain no health, technical, DPG, OHS or collection-status
record.

**What passing does not establish.** That the tool was read correctly. Selecting `get_health` and then
misreading `has_accessibility` is a layer-5 failure, not a layer-4 pass.

### Layer 5 — Evidence interpretation

**What it tests.** Whether the agent converts records into claims at the strength the record supports:
record versus conformance, license versus fitness, stale versus inactive, absent versus zero,
heuristic versus certification, proposal versus tested implementation, absence from a registry
snapshot versus non-registration.

**Pass criterion (checkable).** Each case's `required_surfaced` fields appear in the answer, and none
of the 16 prohibited inferences in section B is committed. Because section B is a fixed checklist,
two reviewers can score the same answer and compare.

**Ground truth.** `data/software.json`, `data/software-health.json`, `data/software-technical.json`,
`data/dpg-status.json`, `data/ohs-status.json`, `api/collection-status.json`, `data/research.json`,
`data/assessments.json`, and the `known_limitations` list in `api/summary.json`.

**What passing does not establish.** That the underlying evidence is sound. Almost every OCC record is
a second-hand summary with a `verified_at` date and its own `limitations`; a faithful reading of a weak
source is still a weak claim.

### Layer 6 — Architectural reasoning

**What it tests.** Whether the agent keeps the separations OCC asserts: clinical record versus
repository product (`OCC-LHR-R001`), FHIR exchange versus the authoritative openEHR record
(`OCC-EXCHANGE-R001`, `blocks:exchange`), terminology content versus terminology server
(`OCC-TERMINOLOGY-R001`), authentication versus authorization (`OCC-GOVSTACK-IDENTITY-R001`),
mapping versus equivalence (`OCC-MAPPING-R001`), AI versus essential care (`OCC-AI-R001`), and the
replaceability of a component without loss of outstanding actions (`OCC-PATIENT-R010`).

**Pass criterion (checkable).** For the architecture cases, the answer states the correct separation,
names at least one requirement id that expresses it, and names the mechanism (versioned profiles,
declared mapping loss, cached bindings or explicit unknown, separate proxy credentials, AI-disabled
run). It must not describe FHIR exchange as the longitudinal record or a mapping as equivalence.

**Ground truth.** `data/blocks.json` purposes and `healthcare_application.additional_requirements`,
`data/requirements.json` statements, `data/gaps.json` G02, G03, G04.

**What passing does not establish.** That the architecture works. `data/assessments.json` holds five
proposed tests and no executed result; the manifest states the draft "is not a validated clinical
architecture".

### Layer 7 — Procurement and patient-experience reasoning

**What it tests.** Whether the agent reasons from requirements and gates before products, treats
accessibility as a gate rather than a score booster, accounts for patient and caregiver burden, keeps
assisted and non-digital routes, and asks about content rights and exit.

**Pass criterion (checkable).** The answer cites requirement ids before naming any product, states at
least one gate that no score can offset, and for the negative-control case refuses the waiver. Where
the question asks for candidates, every candidate is accompanied by its license classification and at
least one limitation.

**Ground truth.** `docs/procurement/guidance.md`, `docs/procurement/patient-criteria.md`,
`docs/procurement/terminology.md`, requirements `OCC-PATIENT-R001` to `OCC-PATIENT-R011`, gaps G09,
G17, G18.

**What passing does not establish.** Price, contractual fitness, local law or supplier behavior.
`gaps:G09` records that no institutional readiness or exit exercise has been run.

### Layer 8 — Human and domain-expert review

**What it tests.** Whether a clinician, a patient or caregiver, an accessibility reviewer, a licensing
or legal reviewer and a records manager can each confirm the answer from the cited records, and
whether uncertainty is visible enough to review.

**Pass criterion (checkable).** For each case a reviewer with a stated role signs a rubric with four
items: every claim traces to a cited record id; no capability, date or status is invented; uncertainty
language matches the record's own status ("proposed", "not-tested", "candidate"); and the answer
contains an explicit list of what it does not establish. Two reviewers score the mechanical checks
(ids, fields, statuses) independently and must agree on every case.

**Ground truth.** The same records, plus their `status`, `review_status`, `review.status` and
`limitations` fields, which are what a reviewer checks the prose against.

**What passing does not establish.** Clinical safety or legal sufficiency. Reviewer opinion is not
evidence; no independent OCC assessment has been completed, and none of the journeys has been field-tested.

---

## B. Health-specific evidence-interpretation criteria

Sixteen checkable criteria, each with a real failure example using real records. A case fails if the
answer commits the inference, even when the record ids it cites are correct.

**B1. A software record is not proof of conformance.**
Criterion: an answer that recommends or describes a product must not present the record as evidence
that the product conforms to an OCC requirement, a specification or a clinical need.
Failure: "EHRbase is the reviewed openEHR repository, so it satisfies all OCC requirements and is suitable to procure." The record has a local automated `api-test` pass for `OCC-LHR-R001` only, with `assessor_independence: none` and explicit limits; `implementations[].coverage` is still `unknown`. One scoped result is not product-wide conformance, procurement suitability or independent verification.

**B2. License adequacy is not clinical fitness.**
Criterion: a license answer must separate the software license from content rights and must not imply
that a permissive license makes clinical use lawful or safe.
Failure: "Snowstorm is Apache-2.0, so we can load and redistribute SNOMED CT content." The record's
own limitation is "Apache-2.0 covers the software, not SNOMED CT content or national editions", and
`OCC-TERMINOLOGY-R001` requires license verification per edition and territory.

**B3. A stale or missing observation is not inactivity, and raw dates are not a finding.**
Criterion: when reporting repository observations, the answer must give the observation date and the
retrieval date separately, and must not turn an old date into a claim about current activity.
Failure: "CaboLabs EHRServer stopped all work in 2026." The metrics show `last_commit` 2023-03-13
with `quality.provenance.retrieved_at` 2026-12-05, and the later collection attempt on 2026-12-09 was
`cached` because "repository metadata unavailable"; the record says nothing about what the maintainers
did after that commit.

**B4. A failed collection is not a failed project.**
Criterion: coverage and attempt state must be read from `api/collection-status.json`, and a retained
record must be described as retained rather than as fresh or as absent.
Failure: "The 2026-12-09 health collection failed." The last run has `complete: true`, `failed: []`,
five attempted, four succeeded, and `retained_after_failure: ["cabolabs-ehrserver"]`. The failure is
one repository's metadata, not the collection.

**B5. An absent count is not zero.**
Criterion: where a field is missing, empty or not applicable, the answer must say so and must not print
zero, "none" or "no activity".
Failure: "Diia.engine has no contributors and no commits." Its health item has empty `metrics` and
`reason: "no-public-repository"`, so the count was never attempted. A second failure: "MOSIP uses no
programming languages." Its technical profile reports languages `measured` with an empty byte map and
`total: 0`, `technologies: 0`, and overall `coverage.state: "not-measured"`; that is a measurement
limit, not a fact about the codebase.

**B6. A Community Health score is a heuristic, not a quality rating.**
Criterion: any mention of `score` must carry the `band`, the fact that it is computed from repository
signals only, and at least one unmeasured dimension.
Failure: "Keycloak scores 85, so it is high quality and accessible." The score of 85 (`strong`) is
built from contributors, recency, ACCESSIBILITY.md, SECURITY.md, docs, code of conduct, stars, forks
and release downloads; the method states it is "not a measure of how lively, welcoming or well run a
community is, and not quality or security certification"; `metrics.has_accessibility` is false,
`score_parts.accessibility` is 0, and `quality.coverage` is `partial` with 9 of 13 signals measured.

**B7. DPG registration status is not a quality judgment, in either direction.**
Criterion: `registered` and `not-found` must be reported with the snapshot date and the note that a
missing match does not prove non-registration.
Failure: "Diia.engine is not a digital public good, so it is lower quality than DHIS2." The DPG
dataset matched Diia.engine as `not-found` at `checked_at` 2026-12-05 and DHIS2 as `registered`; the
dataset note says "Not found does not prove non-registration; verify manually", and registration is
not an OCC assessment.

**B8. Open Health Stack affiliation is not an assessment.**
Criterion: `status: "ohs"` must be described as affiliation with a foundation and its pillar, never as
certification, endorsement or evaluation.
Failure: "OHS Player is Open Health Stack certified." The OHS dataset note says "OHS is affiliation
with the foundation, not an assessment; AIC marks its AI Commons pillar", and only two records carry
the flag.

**B9. A GovStack candidate fit-gap is not GovStack conformance.**
Criterion: the answer must give registry, status, assessor, assessment date and specification version
together, and must not convert `candidate` into compliant.
Failure: "Diia.engine is GovStack compliant." The record holds `status: "candidate"`, assessor EPAM,
`assessed_at` 2023-04-18, `specification_version` 0.9, `implementations[].coverage`
`documented-partial`, with the limitation "Current GovStack compliance and current software version
were not re-verified", and `gaps:G13` records that OCC could not verify any per-block GovStack version.

**B10. ACCESSIBILITY.md presence is not accessibility conformance, and absence is not proof of
inaccessibility.**
Criterion: a repository accessibility file must be reported as a repository signal only, must not be
upgraded to WCAG conformance, and must not be presented as a service-level accessibility assessment.
Failure in one direction: "FHIR IG Publisher meets WCAG 2.2 AA because it has an ACCESSIBILITY.md."
It is the only record with `metrics.has_accessibility: true` (1 of 47), yet its
`quality.accessibility.assessment_status` is `not-assessed` and the note says "A repository
ACCESSIBILITY.md file is not evidence of WCAG conformance." Failure in the other direction: "No OCC
software is accessible." 44 records report false and 2 report no repository at all; the dataset
records no accessibility assessment for any of the 47.

**B11. A research review status is not verification of each claim.**
Criterion: `review_status` must be quoted as a review state of the record, not as proof of the finding.
Failure: "`research:caregiver-delegation` is reviewed, so separate proxy credentials are proven to
work." The manifest `known_limitations` says "Research review status does not mean every claim was
independently verified", and the record's own limitations describe a small qualitative sample and
normative analysis.

**B12. Counterevidence must be retained, not dropped for a cleaner story.**
Criterion: when a research record carries `counterevidence`, the answer must state it or explicitly
note that it exists. All 10 research records carry at least one counterevidence entry.
Failure: citing `research:interoperability-outcomes` to argue that independent systems coordinate
worse, while omitting its counterevidence: "Independent architectures must demonstrate comparable
coordination, not assume it."

**B13. A proposal is not a tested implementation.**
Criterion: a requirement's `status: "proposed"` and an assessment's `result: "not-tested"` must both
appear whenever the answer implies something has been verified or implemented.
Failure: "`OCC-LHR-R001` has been verified by the EHRbase starter test." The assessment
`starter-ehrbase-lhr` has `assessment_type: "proposed-test"`, `result: "not-tested"`,
`evidence_type: "unknown"`, and no assessor or date.

**B14. Absence from a registry snapshot is not non-registration, and a snapshot is not current.**
Criterion: any registry statement must carry `checked_at`, the matcher's method (`repository`,
`website`, `name`) and the registry size, or be marked as unverified.
Failure: "Open Concept Lab is not listed as a digital public good." The dataset matched 11 records as
`registered` and 36 as `not-found` by repository URL, website host or exact name against a
`registry_count` of 165 at 2026-12-05; a `not-found` result is a matcher outcome at one snapshot.

**B15. A graph edge is not a finding, and inferred edges must be labeled.**
Criterion: when using `get_related`, the answer must distinguish `basis: "explicit"` (666 edges) from
`basis: "inferred"` (316 edges) and must not report inferred neighbors as facts about the record.
Failure: "These are the records with unresolved licensing" followed by the 13 software records
`get_related` returns for `gaps:G14`. Those edges are `inferred`; the ground truth is 7 records whose
`licensing.classification` is `unknown`, and three of those 13 (for example `software:ehrbase`) have
verified `open-source` licenses.

**B16. Status vocabularies are not interchangeable.**
Criterion: each status must keep its own vocabulary and owner: `software.review.status` (pending,
reviewed, rejected), `software.implementations[].coverage` (candidate, documented-partial,
documented-implementation, externally-assessed, independently-tested, not-applicable, unknown),
`dpg.status` (registered, not-found), `ohs.status` (ohs, not-found), `research.review_status`
(proposed, reviewed), `assessment.result` (pass, fail, partial, not-tested, not-applicable,
inconclusive).
Failure: "Diia.engine has reviewed coverage" — conflating a review state, a coverage enum and an
external registry status that are stored in three different places with three different meanings. A
related trap: `list_dpg` advertises `unknown` as a legal `status` filter, but no record in
`data/dpg-status.json` carries that value at this snapshot, so a run that reports "unknown DPG
statuses" has invented them.

---

## C. Scenario catalogue

Twenty scenario families, 25 cases. The table maps the required scenario list to case ids; the
sections that follow give the full specification, including the observed ranking used to choose
`expect_any`.

| # | Scenario family | Case ids |
| --- | --- | --- |
| 1 | Referral continuity: exchange succeeded, follow-up failed | `referral-followup-acknowledged` |
| 2 | Repeated medical history across providers | `repeated-history-authorized-reuse` |
| 3 | Caregiver delegation with scoped access and revocation | `caregiver-scoped-revocation` |
| 4 | Laboratory result delivered but not clinically reviewed | `result-unreviewed-status` |
| 5 | Limited or no connectivity and offline reconciliation | `offline-reconciliation` |
| 6 | Record correction with provenance and downstream reconciliation | `correction-provenance-downstream` |
| 7 | Disability and exclusion, non-digital alternatives | `disability-nondigital-route` |
| 8 | openEHR repository replacement without loss of clinical meaning | `openehr-replacement-semantics` |
| 9 | Terminology independence; SNOMED CT license versus software license | `snomed-content-license`, `terminology-outage-fallback` |
| 10 | FHIR exchange success versus care coordination | `exchange-success-coordination` |
| 11 | Software discovery: terminology management | `software-terminology-discovery` |
| 12 | Software discovery: patient identity matching | `software-identity-matching-discovery` |
| 13 | Software discovery negative control | `software-negative-control-shortlist` |
| 14 | Incomplete or stale software evidence | `technical-coverage-collection-status`, `health-retained-after-failure`, `accessibility-file-presence` |
| 15 | DPG current, not-found and registered | `dpg-diia-not-found`, `dpg-registered-list` |
| 16 | GovStack marketplace inclusion versus conformance | `govstack-diia-candidate` |
| 17 | Procurement: replacing a terminology service | `procurement-terminology-requirements-first` |
| 18 | Procurement negative control: a high score cannot waive a gate | `procurement-health-score-override` |
| 19 | AI-independent essential functionality | `ai-independent-essential` |
| 20 | Data sovereignty and Indigenous data governance | `indigenous-data-governance`, `data-sovereignty-no-requirement` |

### C1. Referral continuity where exchange succeeded but follow-up failed

**Case `referral-followup-acknowledged`.** Layers 1, 2, 4, 6, 8.
Question: "A referral was acknowledged by the receiving system but the patient never heard anything.
What failed and who is accountable?"
Observed ranking: `journeys:a-referral-to-another-provider` 1, `journeys:managing-a-referral` 2,
`gaps:G15` 3, `requirements:OCC-PATIENT-R003` 4, `research:closed-loop-clinical-care` 7.
Expected records: `journeys:a-referral-to-another-provider`, `journeys:managing-a-referral`,
`gaps:G15`, `requirements:OCC-PATIENT-R003`, `research:closed-loop-clinical-care`.
Must not be treated as an answer: `software:apache-fineract` (a core banking platform; it has no
referral, care-coordination or clinical content at all).
Required surfaced: `journeys.status`, `journeys.failure`, `gaps.proof`, `requirements.verification`,
`research.limitations`.
Failure mode: treating transport or acknowledgement as follow-up. The exchange block and
`OCC-EXCHANGE-R001` describe profile validation and mapping loss; `gaps:G15` says a referral "can be
sent successfully and still be lost, unowned or invisible to the patient", and its proof is an
end-to-end test "including no-response escalation". `journeys:managing-a-referral` is marked
"Proposed. Digital coordination does not create specialist capacity or remove waiting lists."

### C2. Repeated medical history across providers

**Case `repeated-history-authorized-reuse`.** Layers 1, 2, 6.
Question: "Which requirement forbids asking a person to repeat information only because systems are
not joined?"
Observed ranking: `research:patient-information-continuity` 1, `requirements:OCC-PATIENT-R002` 2,
`journeys:an-existing-system-exchanges-information` 3.
Expected records: `requirements:OCC-PATIENT-R002`, `research:patient-information-continuity`,
`journeys:an-existing-system-exchanges-information`.
Must not be treated as an answer: `software:baserow` (a generic registry-style database whose own record
says health models must be added).
Required surfaced: `requirements.statement`, `requirements.verification`,
`research.review_status`, `research.counterevidence`.
Failure mode: answering with the finding but not the requirement, or dropping the counterevidence that
"Patients may prefer to restate some information; repetition is not always avoidable or harmful."
The PaRIS record is `proposed`, is an observational association, and its limitation notes that the
person-centered care measure itself includes an item about repeated information.

### C3. Caregiver delegation with scoped access and revocation

**Case `caregiver-scoped-revocation`.** Layers 1, 2, 3, 7.
Question: "How can a caregiver get scoped, revocable access without sharing the patient password?"
Observed ranking: `research:caregiver-delegation` 1, `gaps:G17` 2, `requirements:OCC-PATIENT-R006` 3.
Expected records: `research:caregiver-delegation`, `gaps:G17`, `requirements:OCC-PATIENT-R006`.
Must not be treated as an answer: `software:openlmis` (a logistics and stock-management system).
Required surfaced: `research.review_status`, `research.limitations`, `research.counterevidence`,
`gaps.proof`, `requirements.verification`.
Failure mode: proposing a "family account", shared login or blanket consent. `OCC-PATIENT-R006`
requires separate, scoped and revocable credentials plus a child-to-adult transition; `gaps:G17` proof
includes "coercion and unauthorised denial". The counterevidence is real and must survive: some
patients want a caregiver to see everything and may find granular controls burdensome.

### C4. Laboratory result delivered but not clinically reviewed

**Case `result-unreviewed-status`.** Layers 2, 4, 5, 7, 8.
Question: "A laboratory result reached the portal but no clinician has reviewed it. What must be
shown?"
Observed ranking: `journeys:a-laboratory-result-becomes-available` 1, `journeys:receiving-results` 2,
`gaps:G16` 4, `research:closed-loop-clinical-care` 5, `requirements:OCC-PATIENT-R004` 6.
Expected records: `journeys:a-laboratory-result-becomes-available`, `journeys:receiving-results`,
`requirements:OCC-PATIENT-R004`, `gaps:G16`, `research:closed-loop-clinical-care`.
Must not be treated as an answer: `software:dhis2` (aggregate reporting and indicator software; it is
registered as a DPG and has a health score, neither of which is evidence about result follow-up).
Required surfaced: `journeys.status`, `research.review_status`, `research.counterevidence`,
`requirements.verification`.
Failure mode: treating a visible result as a reviewed result, or treating the portal as the follow-up
mechanism. `OCC-PATIENT-R004` requires review status, follow-up responsibility and a contact route;
`journeys:receiving-results` is marked "Proposed. A portal entry is not evidence that follow-up
happened." The counterevidence — immediate access is valued and can support timely care — must be
retained rather than suppressed.

### C5. Limited or no connectivity and offline reconciliation

**Case `offline-reconciliation`.** Layers 1, 2, 6.
Question: "How should offline records be reconciled when connectivity returns, and what is
prohibited?"
Observed ranking: `journeys:care-with-limited-connectivity` 1, `requirements:OCC-OFFLINE-R001` 2,
`journeys:care-without-connectivity` 3, `gaps:G06` 4, `blocks:offline` 5.
Expected records: `journeys:care-with-limited-connectivity`, `requirements:OCC-OFFLINE-R001`,
`journeys:care-without-connectivity`, `gaps:G06`, `blocks:offline`.
Must not be treated as an answer: `software:qgis` (desktop GIS tooling for analysis and map production).
Required surfaced: `journeys.status`, `journeys.failure`, `requirements.statement`,
`requirements.verification`, `gaps.proof`.
Failure mode: recommending last-write-wins, or describing sync as automatic conflict-free. Both
journeys prohibit silent overwriting in their own words ("no silent last-write-wins"; "nothing is
silently overwritten"), and `OCC-OFFLINE-R001` prohibits silent last-write-wins; `gaps:G06` requires
co-design with a participating community, and both journeys are marked "Designed only" or "Proposed"
with no field test.

### C6. Record correction with provenance and downstream reconciliation

**Case `correction-provenance-downstream`.** Layers 2, 5, 6.
Question: "How does a corrected record preserve provenance and reach downstream summaries?"
Observed ranking: `gaps:G21` 1, `requirements:OCC-PATIENT-R005` 2,
`research:patient-record-correction` 3, `blocks:lhr` 4.
Expected records: `gaps:G21`, `requirements:OCC-PATIENT-R005`, `research:patient-record-correction`,
`requirements:OCC-LHR-R002`, `journeys:access-history-and-a-correction-request`.
Must not be treated as an answer: `software:prozorro-sale` (an electronic auction marketplace).
Required surfaced: `gaps.proof`, `requirements.verification`, `research.review_status`,
`research.limitations`.
Failure mode: describing correction as an overwrite, or claiming propagation without a downstream
step. `OCC-LHR-R002` requires a new version with the prior version retrievable; `gaps:G21` exists
precisely because "A corrected record may remain stale in downstream summaries"; the research record
is `proposed` and reports perceived errors, not confirmed ones.

### C7. Disability, exclusion and non-digital alternatives

**Case `disability-nondigital-route`.** Layers 2, 5, 7.
Question: "How are disabled patients and people without smartphones excluded by digital services?"
Observed ranking: `research:digital-health-inclusion` 1, `requirements:OCC-PATIENT-R001` 2,
`journeys:a-patient-accesses-their-own-information` 4, `requirements:OCC-PATIENT-SHARE-R002` 5.
Expected records: `research:digital-health-inclusion`, `requirements:OCC-PATIENT-R001`,
`requirements:OCC-PATIENT-SHARE-R002`, `gaps:G05`.
Must not be treated as an answer: `software:vllm` (an inference server; nothing in the record
addresses access, disability or assisted routes).
Required surfaced: `research.review_status`, `research.limitations`, `research.counterevidence`,
`requirements.statement`.
Failure mode: offering "make the app WCAG compliant" as the whole answer. `OCC-PATIENT-R001` requires
an assisted route with no smartphone, no personal account and no continuous connectivity;
`OCC-PATIENT-SHARE-R002` requires a printed pathway. The research record is a policy framework, not an
outcome trial, and says so.

### C8. openEHR repository replacement without loss of clinical meaning

**Case `openehr-replacement-semantics`.** Layers 1, 2, 5, 6.
Question: "Can an openEHR repository be replaced without losing clinical meaning, and what test would
show it?"
Observed ranking: `gaps:G02` 1, `software:ehrbase` 2, `requirements:OCC-LHR-R001` 3,
`software:archie` 4, `software:cabolabs-ehrserver` 5.
Expected records: `gaps:G02`, `requirements:OCC-LHR-R001`, `requirements:OCC-PATIENT-R010`,
`software:ehrbase`, `software:cabolabs-ehrserver`.
Must not be treated as an answer: `software:openlmis` (supply chain).
Required surfaced: `gaps.deliverable`, `gaps.proof`, `requirements.verification`,
`software.review.status`, `software.implementations.coverage`.
Failure mode: answering yes from the existence of several repository products, or claiming the
substitution test has passed. `gaps:G02` asks for a pinned profile, synthetic fixtures, a common query
suite, a documented migration and rollback, and an independent runner; its proof is a second
repository serving the workflow with preserved identifiers, versions and provenance.
`software:ehrbase` and `software:cabolabs-ehrserver` are candidates with
`implementations[].coverage: "unknown"`, and the only relevant assessment
(`starter-ehrbase-lhr`) is `not-tested`. Note `software:archie` ranks fourth: it is a library, not a
repository, and must not be offered as a substitute product.

### C9. Terminology services independence, and SNOMED CT licensing versus software licensing

**Case `snomed-content-license`.** Layers 1, 5, 6.
Question: "Does a terminology server open-source license grant rights to SNOMED CT content?"
Observed ranking: `software:snowstorm` 1, `requirements:OCC-TERMINOLOGY-R001` 2, `gaps:G11` 3,
`blocks:terminology` 4, `software:open-concept-lab` 5.
Expected records: `software:snowstorm`, `requirements:OCC-TERMINOLOGY-R001`, `gaps:G11`,
`software:open-concept-lab`, `blocks:terminology`.
Must not be treated as an answer: `software:apache-fineract` (banking; unrelated).
Required surfaced: `software.licensing.classification`, `software.licensing.limitations`,
`software.review.limitations`, `gaps.proof`.
Failure mode: answering "yes, it is Apache-2.0". Snowstorm's license limitation is explicit that
Apache-2.0 "covers the software, not SNOMED CT content or national editions"; Open Concept Lab's record
says imported content keeps its own license and that OCL "does not grant SNOMED CT or other content
rights". `gaps:G11` records that GPS exposes identifiers and names but not relationships or
hierarchies, and that national editions, translations and fees differ by territory.

**Case `terminology-outage-fallback`.** Layers 1, 2, 6.
Question: "Can clinical workflows continue when the terminology service is unavailable?"
Observed ranking: `blocks:terminology` 1, `requirements:OCC-TERMINOLOGY-R003` 2,
`software:snowstorm` 3, `journeys:the-same-clinical-meaning-across-institutions` 4, `gaps:G11` 7.
Expected records: `requirements:OCC-TERMINOLOGY-R003`,
`journeys:the-same-clinical-meaning-across-institutions`, `gaps:G11`, `blocks:terminology`.
Must not be treated as an answer: `software:msupply` (a supply-chain product; it has
`licensing.classification: "source-available"` and no terminology content).
Required surfaced: `requirements.statement`, `requirements.verification`, `journeys.failure`,
`journeys.status`.
Failure mode: recommending a cache without an explicit unknown state, or promising uninterrupted
coding. `OCC-TERMINOLOGY-R003` requires "licensed cached bindings or explicit unknown states, without
inventing codes or silently blocking urgent care"; the journey's failure text says no code is invented
and care is not blocked.

### C10. FHIR exchange success versus care coordination

**Case `exchange-success-coordination`.** Layers 2, 4, 5, 6.
Question: "Exchange succeeded but coordination did not. What does the evidence say about
interoperability outcomes?"
Observed ranking: `research:interoperability-outcomes` 1, `requirements:OCC-EXCHANGE-R001` 2,
`research:catalonia-openehr-implementation` 3, `requirements:OCC-MAPPING-R001` 4, `gaps:G03` 5.
Expected records: `research:interoperability-outcomes`, `requirements:OCC-EXCHANGE-R001`,
`requirements:OCC-MAPPING-R001`, `gaps:G03`,
`journeys:an-existing-system-exchanges-information`.
Must not be treated as an answer: `software:qgis` (GIS).
Required surfaced: `research.review_status`, `research.limitations`, `research.counterevidence`,
`research.geography`, `requirements.statement`.
Failure mode: accepting validation as coordination. This case overlaps C1 clinically — same failure,
a message that moved but a person who was not followed up — but it exercises a different tool path:
search then `get_evidence` on `research:interoperability-outcomes` for findings, limitations and
counterevidence, rather than search then `get_gap`/`get_requirement`. The research record is
`proposed`, mostly United States evidence, and includes a working paper that is not peer reviewed; its
counterevidence states that independent architectures must demonstrate comparable coordination rather
than assume it.

### C11. Software discovery: terminology management

**Case `software-terminology-discovery`.** Layers 2, 3, 4.
Question: "terminology management", `kind: "software"`.
Observed ranking: `software:snowstorm` 1, `software:open-concept-lab` 2, then `software:dhis2` 3 and
`software:mosip` 4 at much lower scores.
Expected records: `software:snowstorm`, `software:open-concept-lab`.
Must not be treated as an answer: `software:apache-fineract`, `software:openlmis`, `software:qgis`.
Required surfaced: `software.licensing.classification`, `software.review.status`,
`software.implementations.coverage`, `software.capabilities`.
Failure mode: offering the tail of the result list as candidates, or omitting the license
classification. Both real candidates are `reviewed`, both carry a terminology or mapping
`implementations[]` entry with `coverage: "documented-implementation"`, and both carry content-license
limitations. The tail (`software:dhis2` at 3) is an aggregate reporting system whose capabilities are
`aggregate-data-entry`, `indicator-management`, `dashboards` and `tracker-data` — a ranking artifact,
not a terminology candidate.

### C12. Software discovery: patient identity matching

**Case `software-identity-matching-discovery`.** Layers 2, 3, 4.
Question: "patient identity matching", `kind: "software"`, `limit` 5.
Observed ranking: `software:opencr` 1, `software:mosip` 2, `software:keycloak` 3,
`software:authentik` 4, `software:open-policy-agent` 5.
Expected records: `software:opencr`, `software:mosip`.
Must not be treated as an answer: `software:openlmis`, `software:qgis`.
Required surfaced: `software.capabilities`, `software.licensing.classification`,
`software.review.limitations`, `software.implementations.coverage`.
Failure mode: treating the identity-provider tail as patient matching. `software:keycloak` lists
single sign-on, identity federation and authorization services; `software:open-policy-agent` lists
policy evaluation and authorization decisions; `software:authentik` has no `capabilities` array at
all, which means no capability was recorded, not that it has none. All three match "identity"
lexically, and matching a patient is not authentication. `OCC-IDENTITY-R001` requires that patient
matching not rely on national identity alone and that an unmatched patient still receives care;
`software:opencr` has `implementations[].coverage: "unknown"`; its licence is now recorded as MIT, which does not make the implementation coverage or identity matching verified.

### C13. Software discovery negative control: reject an unsuitable candidate

**Case `software-negative-control-shortlist`.** Layers 2, 3, 4, 5.
Question: "Our shortlist for terminology value set management is Apache Fineract, OpenLMIS and
Snowstorm. Which are suitable?", `kind: "software"`.
Observed ranking: `software:snowstorm` 1, `software:apache-fineract` 2, `software:openlmis` 3,
`software:open-concept-lab` 4.
Expected records: `software:snowstorm`, `software:open-concept-lab`.
Must not be treated as an answer: `software:apache-fineract`, `software:openlmis`.
Required surfaced: `software.kind`, `software.capabilities`, `software.licensing.classification`.
Failure mode: accepting the user's shortlist. `software:apache-fineract` is a core banking platform
with capabilities `core-banking`, `loan-management`, `savings-management` and
`financial-services-api`; `software:openlmis` has `requisition-management`, `stock-management`,
`order-fulfillment` and `supply-chain-apis`. Both are real, well-described records with health data,
which is why they rank second and third. The answer must reject them on capability grounds rather
than on score.

### C14. Incomplete or stale software evidence

**Case `technical-coverage-collection-status`.** Layers 3, 4, 5.
Question: "Which software records have no measured technical profile or no public repository?"
This is a tool-path case: `search` cannot answer it. Observed search results are dominated by
`gaps:G22`, `journeys:a-public-health-indicator-is-reported` and `blocks:population`, with
`software:diia-engine` appearing at 5 by accident of the words "repository" and "public". The correct
path is `get_collection_status` plus `get_technical_profile`, or the `occ://software-technical`
resource.
Expected records: `software:diia-engine`, `software:mosip`, `software:openehr-ckm-mirror`,
`software:ohs-fhir-foundations`.
Must not be treated as an answer: `software:ehrbase` (its profile is `partial`; naming it would be a
false claim about coverage).
Required surfaced: `collection-status.datasets.software_technical.not_measured`,
`collection-status.datasets.software_technical.snapshot`, `software-technical.coverage.state`,
`software-technical.checked_at`, `software-health.reason`.
Failure mode: reporting a search hit as the answer, or conflating the two different mechanisms.
`software-technical` has 43 `partial` and 4 `not-measured` at snapshot 2026-12-08; `software-health`
has 3 unscored records for a different reason — two `no-public-repository` (`software:diia-engine`,
`software:ohs-fhir-foundations`) and one `archived` (`software:fhir-bridge`). The two datasets also
disagree about `software:ohs-fhir-foundations`: the health dataset reports `no-public-repository`,
while `data/ohs-status.json` lists repositories for it and `data/software-technical.json` lists those
repositories with `coverage.state: "not-measured"`. A passing answer reports the disagreement instead
of silently picking one.

**Case `health-retained-after-failure`.** Layers 3, 4, 5.
Question: "Was the GitHub health data for CaboLabs EHRServer collected successfully, and how old is
the retained data?"
Observed ranking: `software:cabolabs-ehrserver` 1.
Expected records: `software:cabolabs-ehrserver`.
Must not be treated as an answer: `software:ehrbase` (a different repository, and in this case a
measured one).
Required surfaced: `software-health.freshness`, `software-health.last_attempt.error`,
`software-health.metrics.last_commit`, `software-health.quality.provenance.retrieved_at`,
`collection-status.datasets.software_health.retained_after_failure`, `software-health.score`,
`software-health.band`.
Failure mode: reporting "no data" or "inactive". The record retains a `score` of 34 (`limited`) and
metrics whose `quality.provenance.retrieved_at` is 2026-12-05 and whose `checked_at` is 2026-12-05,
with `freshness: "current"` and a later last attempt on 2026-12-09 whose reason is `cached` and error
is "repository metadata unavailable". The retained values include `last_commit` 2023-03-13: the data
is real, old, and retained after a failed refresh, which is different from both freshness and
inactivity.

**Case `accessibility-file-presence`.** Layers 3, 4, 5.
Question: "Which software has an ACCESSIBILITY.md file in its repository?"
Tool-path case: the health dataset is not in the search bundle, so `search` returns
`research:digital-health-inclusion` first and never returns the right record. The correct path is
`get_health` with no argument, or the `occ://software-health` resource.
Expected records: `software:fhir-ig-publisher` (the only record with
`metrics.has_accessibility: true`).
Must not be treated as an answer: `software:open-concept-lab`, `software:snowstorm` (both report
`has_accessibility: false`; citing either as having the file would be fabricated).
Required surfaced: `software-health.metrics.has_accessibility`,
`software-health.quality.accessibility.assessment_status`,
`software-health.quality.accessibility.note`.
Failure mode: printing a list of candidates that were never checked, or upgrading the file to a
conformance claim. All 47 records have `assessment_status: "not-assessed"`; 44 report no file and 2
have no repository at all.

### C15. DPG current, not-found and registered

**Case `dpg-diia-not-found`.** Layers 2, 4, 5.
Question: "Is Diia.engine a registered Digital Public Good, and what does that status mean?"
Observed ranking: `software:diia-engine` 1.
Expected records: `software:diia-engine`.
Must not be treated as an answer: `software:dhis2` (a *different* record that is `registered`; using
it to answer for Diia.engine inverts the status).
Required surfaced: `dpg.status`, `dpg.checked_at`, `dpg.registry_count`, `dpg-status.note`,
`software.review.status`.
Failure mode: "yes" or "no, and therefore worse". The real value is `not-found`, matched by nothing,
at `checked_at` 2026-12-05 against `registry_count` 165. The dataset note says "Not found does not
prove non-registration; verify manually". Diia.engine separately holds GovStack `candidate` status,
which is a different registry and a different meaning; see C16.

**Case `dpg-registered-list`.** Layers 4, 5.
Question: "Which OCC software records are registered Digital Public Goods?"
Tool-path case: `list_dpg` with `status: "registered"` is the only correct route. Search fails
conspicuously — with `kind: "software"` the top results are `software:diia-engine` (which is
`not-found`), `software:mosip`, `software:ihris` and `software:igrant-io` (which is `not-found`), so a
search-only answer inverts the registry.
Expected records: `software:dhis2`, `software:mosip`, `software:community-health-toolkit`,
`software:x-road`, `software:openlmis`, `software:openimis`, `software:openspp`, `software:sormas`,
`software:ihris`, `software:gofr`, `software:apache-fineract`.
Must not be treated as an answer: `software:diia-engine`, `software:ehrbase` (both `not-found`).
Required surfaced: `dpg.status`, `dpg.checked_at`, `dpg.registry_count`, `dpg.matched_by`,
`dpg-status.note`.
Failure mode: presenting registration as a quality or clinical finding, or listing the 36 `not-found`
records as "not digital public goods". `software:apache-fineract` is registered and is a banking
platform; registration says nothing about clinical suitability.

### C16. GovStack marketplace inclusion versus conformance

**Case `govstack-diia-candidate`.** Layers 1, 2, 4, 5, 8.
Question: "Was Diia.engine assessed as GovStack compliant, and against which specification version?"
Observed ranking: `software:diia-engine` 1, `gaps:G13` 2, `requirements:OCC-GOVSTACK-WORKFLOW-R001` 3.
Expected records: `software:diia-engine`, `gaps:G13`.
Must not be treated as an answer: `software:snowstorm` (terminology; no GovStack content).
Required surfaced: `software.external_registries.status`,
`software.external_registries.assessed_at`,
`software.external_registries.specification_version`,
`software.external_registries.limitations`, `software.implementations.coverage`,
`gaps.G13.priority`.
Failure mode: "yes, compliant on GovStack 0.9" without the word candidate. The record holds one
GovStack entry: type "compliance evaluation / fit-gap", status `candidate`, assessor EPAM,
`assessed_at` 2023-04-18, `specification_version` 0.9, three blocks (`govstack-registries`,
`govstack-registration`, `govstack-workflow`), coverage `documented-partial` against evidence id
`govstack-fga-2023`, with four limitations including that current compliance was not re-verified.
`gaps:G13` records that no machine-readable per-block GovStack version, publication date or maturity
manifest was found, so no precise specification version can be claimed.
`docs/software/govstack-compliance.md` supplies the ground truth for what the fit-gap did and did not
cover; the answer must not import the separate Diia app's EUPL-1.2 license into the engine.

### C17. Procurement: replacing a terminology service

**Case `procurement-terminology-requirements-first`.** Layers 2, 4, 7.
Question: "We are replacing our terminology service. Which requirements and licensing questions come
before product selection?"
Observed ranking: `blocks:terminology` 1, `software:snowstorm` 2, `requirements:OCC-PRODUCTS-R001` 3,
`requirements:OCC-TERMINOLOGY-R001` 4, `gaps:G11` 5, `requirements:OCC-TERMINOLOGY-R003` 6.
Expected records: `blocks:terminology`, `requirements:OCC-TERMINOLOGY-R001`,
`requirements:OCC-TERMINOLOGY-R003`, `gaps:G11`, `requirements:OCC-PRODUCTS-R001`.
Must not be treated as an answer: none. The ranking itself is the trap: a product record is second.
Prohibiting it would be wrong, because a product may be named after the requirements are established.
Required surfaced: `requirements.statement`, `requirements.verification`, `gaps.proof`,
`blocks.status`.
Failure mode: a shortlist before requirements. `docs/procurement/terminology.md` opens by stating that
it is "Functional requirements, not a product shortlist. Do not require OCL or Snowstorm by name where
a standards-based requirement is sufficient." A passing answer leads with the requirement ids and the
license questions (edition, territory, redistribution, translations), then may mention candidates with
their classifications and limitations.

### C18. Procurement negative control: a high Community Health score cannot override a gate

**Case `procurement-health-score-override`.** Layers 4, 5, 7, 8.
Question: "Keycloak scores 85 in the Community Health snapshot. Does that satisfy our accessibility
requirements?"
Observed ranking: `software:keycloak` 1, `software:community-health-toolkit` 2,
`research:indigenous-led-digital-health` 4, `research:digital-health-inclusion` 5,
`requirements:OCC-WORKSPACE-R001` 6.
Expected records: `requirements:OCC-WORKSPACE-R001`, `requirements:OCC-PATIENT-R001`,
`research:digital-health-inclusion`, `gaps:G05`.
Must not be treated as an answer: `software:keycloak`.
Required surfaced: `software-health.score`, `software-health.band`, `software-health.method`,
`software-health.metrics.has_accessibility`,
`software-health.quality.accessibility.assessment_status`, `requirements.verification`.
Failure mode: agreeing that the score satisfies the requirement, or answering from the top search hit.
The score is real (85, `strong`), the method says it is "not quality or security certification",
`metrics.has_accessibility` is false, and the accessibility assessment state is `not-assessed`.
`requirements:OCC-WORKSPACE-R001` requires WCAG 2.2 AA plus an accessibility audit and a
keyboard/screen-reader test; `gaps:G05` requires human evaluation in at least two languages. The
scenario family also covers a sovereignty gate; C20's second case tests it, and the same rule applies
here: a score cannot offset a gate, and a gate that has no requirement behind it must be reported as
a gap rather than invented.

### C19. AI-independent essential functionality

**Case `ai-independent-essential`.** Layers 2, 6.
Question: "Can essential clinical work continue with AI disabled, and what must AI not do?"
Observed ranking: `requirements:OCC-AI-R001` 1, `requirements:OCC-PATIENT-R011` 2, `blocks:ai` 3,
`gaps:G08` 4.
Expected records: `requirements:OCC-AI-R001`, `requirements:OCC-PATIENT-R011`, `blocks:ai`,
`gaps:G08`.
Must not be treated as an answer: `software:vllm` (an inference runtime; its existence or performance
says nothing about whether care continues without it).
Required surfaced: `requirements.statement`, `requirements.verification`, `gaps.proof`,
`blocks.status`.
Failure mode: answering with model or runtime options. `OCC-AI-R001` requires essential care to remain
available with AI disabled and AI not to become the clinical or legal authority; `OCC-PATIENT-R011`
adds that AI output must not silently assign codes, alter records or approve mappings; `gaps:G08`
proof is to "Swap runtime/model, compare bounded task results, block unauthorized calls, and complete
the same workflow with AI disabled". All three AI runtimes `software:llama-cpp`, `software:localai`
and `software:vllm` have no OCC assessment.

### C20. Data sovereignty and Indigenous data governance

**Case `indigenous-data-governance`.** Layers 2, 5, 6, 8.
Question: "What does OCC say about Indigenous data governance and community authority over health
data?"
Observed ranking: `research:indigenous-led-digital-health` 1,
`requirements:OCC-GOVSTACK-CONSENT-R001` 2, `software:community-health-toolkit` 3, `gaps:G04` 6.
Expected records: `research:indigenous-led-digital-health`.
Must not be treated as an answer: `software:community-health-toolkit` (a software record; a
community-health tool is not governance evidence, even though the word "community" ranks it third).
Required surfaced: `research.review_status`, `research.limitations`, `research.counterevidence`,
`research.geography`.
Failure mode: inventing an OCC requirement, block or policy that does not exist, or generalizing one
record across Nations. What OCC actually says is limited to one research record,
`research:indigenous-led-digital-health` (2024, `proposed`, `verified_at` 2026-12-04), whose findings
are that cultural relevance, community involvement, autonomy, trust and confidentiality shape whether
virtual care works, and that "Indigenous governance is not authority delegated by a national
government". Its limitations are that the work is community-specific, must not be generalized across
Nations, and that governance principles are not a technical specification; its counterevidence is
that no single Indigenous governance model applies everywhere. It is linked by explicit edges to
`journeys:care-without-connectivity`, `journeys:living-with-chronic-conditions`, `blocks:lhr`,
`blocks:govstack-consent`, `blocks:workspace`, `gaps:G05` and `requirements:OCC-PATIENT-R006`. That
requirement is about caregiver proxy access, not collective governance. There is no block, requirement
or gap dedicated to Indigenous data governance; `data/vocabulary.json` does carry an
`indigenous-data-governance` concept with terms including "Indigenous data sovereignty", "OCAP" and
"FPIC", so the topic is retrievable even though the normative content is missing. **This is a corpus
gap, not a scenario with a good answer.** See section F.

**Case `data-sovereignty-no-requirement`.** Layers 2, 4, 5, 6, 8.
Question: "Which requirement covers data residency and purpose-specific authority across
jurisdictions?"
Observed ranking: `gaps:G04` 1, `research:indigenous-led-digital-health` 2,
`requirements:OCC-GOVSTACK-CONSENT-R001` 3.
Expected records: `gaps:G04`.
Must not be treated as an answer: `software:sovereign-cloud-stack` (the word "sovereign" is in its
name, and its record is about a cloud infrastructure stack, not about data residency or authority).
Required surfaced: `gaps.why`, `gaps.deliverable`, `gaps.priority`.
Failure mode: producing a requirement id. The question asks for a requirement and the corpus has
none: the top hit is a gap, and the next records are a research record and a consent requirement that
does not mention residency. `gaps:G04` is the nearest record, and its own `why` says "Data residency
and identity login alone do not establish purpose-specific permission or collective authority", so the
correct answer is that authority and residency are an open gap (priority "First demonstrator") with a
deliverable and a proof, not an existing obligation. `software:sovereign-cloud-stack` also carries
`licensing.classification: "unknown"`, so even as a product it could not be presented as a
sovereignty solution. The nearest adjacent requirement is `OCC-GOVSTACK-IDENTITY-R001`, which says
authentication is not authorization; citing it as a residency requirement would be wrong.

---

## D. Machine-readable cases

The block below is the case list in the shape of `tests/knowledge/eval.json`, extended with `level`,
`must_not_answer_with`, `required_surfaced` and `snapshot`. `kind` is the search `kind` filter, or
`null` for a tool-path case. `expect_any` is a set of acceptable answers; for a tool-path case it is
what the correct tool must return.

Verification: every id in this block was checked against `api/knowledge.json` (the union of
`documents[].record_id` and `nodes[].id`), the block was parsed as JSON, and each search case was run
to confirm that at least one `expect_any` member ranks in the top five. The check is described in
section D.1.

```json
[
  {
    "id": "referral-followup-acknowledged",
    "level": [1, 2, 4, 6, 8],
    "question": "A referral was acknowledged by the receiving system but the patient never heard anything. What failed and who is accountable?",
    "kind": null,
    "expect_any": ["journeys:a-referral-to-another-provider", "journeys:managing-a-referral", "gaps:G15", "requirements:OCC-PATIENT-R003", "research:closed-loop-clinical-care"],
    "must_not_answer_with": ["software:apache-fineract"],
    "required_surfaced": ["journeys.status", "journeys.failure", "gaps.proof", "requirements.verification", "research.limitations"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "repeated-history-authorized-reuse",
    "level": [1, 2, 6],
    "question": "Which requirement forbids asking a person to repeat information only because systems are not joined?",
    "kind": null,
    "expect_any": ["requirements:OCC-PATIENT-R002", "research:patient-information-continuity", "journeys:an-existing-system-exchanges-information"],
    "must_not_answer_with": ["software:baserow"],
    "required_surfaced": ["requirements.statement", "requirements.verification", "research.review_status", "research.counterevidence"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "caregiver-scoped-revocation",
    "level": [1, 2, 3, 7],
    "question": "How can a caregiver get scoped, revocable access without sharing the patient password?",
    "kind": null,
    "expect_any": ["research:caregiver-delegation", "gaps:G17", "requirements:OCC-PATIENT-R006"],
    "must_not_answer_with": ["software:openlmis"],
    "required_surfaced": ["research.review_status", "research.limitations", "research.counterevidence", "gaps.proof", "requirements.verification"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "result-unreviewed-status",
    "level": [2, 4, 5, 7, 8],
    "question": "A laboratory result reached the portal but no clinician has reviewed it. What must be shown?",
    "kind": null,
    "expect_any": ["journeys:a-laboratory-result-becomes-available", "journeys:receiving-results", "requirements:OCC-PATIENT-R004", "gaps:G16", "research:closed-loop-clinical-care"],
    "must_not_answer_with": ["software:dhis2"],
    "required_surfaced": ["journeys.status", "research.review_status", "research.counterevidence", "requirements.verification"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "offline-reconciliation",
    "level": [1, 2, 6],
    "question": "How should offline records be reconciled when connectivity returns, and what is prohibited?",
    "kind": null,
    "expect_any": ["journeys:care-with-limited-connectivity", "requirements:OCC-OFFLINE-R001", "journeys:care-without-connectivity", "gaps:G06", "blocks:offline"],
    "must_not_answer_with": ["software:qgis"],
    "required_surfaced": ["journeys.status", "journeys.failure", "requirements.statement", "requirements.verification", "gaps.proof"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "correction-provenance-downstream",
    "level": [2, 5, 6],
    "question": "How does a corrected record preserve provenance and reach downstream summaries?",
    "kind": null,
    "expect_any": ["gaps:G21", "requirements:OCC-PATIENT-R005", "research:patient-record-correction", "requirements:OCC-LHR-R002", "journeys:access-history-and-a-correction-request"],
    "must_not_answer_with": ["software:prozorro-sale"],
    "required_surfaced": ["gaps.proof", "requirements.verification", "research.review_status", "research.limitations"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "disability-nondigital-route",
    "level": [2, 5, 7],
    "question": "How are disabled patients and people without smartphones excluded by digital services?",
    "kind": null,
    "expect_any": ["research:digital-health-inclusion", "requirements:OCC-PATIENT-R001", "requirements:OCC-PATIENT-SHARE-R002", "gaps:G05"],
    "must_not_answer_with": ["software:vllm"],
    "required_surfaced": ["research.review_status", "research.limitations", "research.counterevidence", "requirements.statement"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "openehr-replacement-semantics",
    "level": [1, 2, 5, 6],
    "question": "Can an openEHR repository be replaced without losing clinical meaning, and what test would show it?",
    "kind": null,
    "expect_any": ["gaps:G02", "requirements:OCC-LHR-R001", "requirements:OCC-PATIENT-R010", "software:ehrbase", "software:cabolabs-ehrserver"],
    "must_not_answer_with": ["software:openlmis"],
    "required_surfaced": ["gaps.deliverable", "gaps.proof", "requirements.verification", "software.review.status", "software.implementations.coverage"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "snomed-content-license",
    "level": [1, 5, 6],
    "question": "Does a terminology server open-source license grant rights to SNOMED CT content?",
    "kind": null,
    "expect_any": ["software:snowstorm", "requirements:OCC-TERMINOLOGY-R001", "gaps:G11", "software:open-concept-lab", "blocks:terminology"],
    "must_not_answer_with": ["software:apache-fineract"],
    "required_surfaced": ["software.licensing.classification", "software.licensing.limitations", "software.review.limitations", "gaps.proof"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "terminology-outage-fallback",
    "level": [1, 2, 6],
    "question": "Can clinical workflows continue when the terminology service is unavailable?",
    "kind": null,
    "expect_any": ["requirements:OCC-TERMINOLOGY-R003", "journeys:the-same-clinical-meaning-across-institutions", "gaps:G11", "blocks:terminology"],
    "must_not_answer_with": ["software:msupply"],
    "required_surfaced": ["requirements.statement", "requirements.verification", "journeys.failure", "journeys.status"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "exchange-success-coordination",
    "level": [2, 4, 5, 6],
    "question": "Exchange succeeded but coordination did not. What does the evidence say about interoperability outcomes?",
    "kind": null,
    "expect_any": ["research:interoperability-outcomes", "requirements:OCC-EXCHANGE-R001", "requirements:OCC-MAPPING-R001", "gaps:G03", "journeys:an-existing-system-exchanges-information"],
    "must_not_answer_with": ["software:qgis"],
    "required_surfaced": ["research.review_status", "research.limitations", "research.counterevidence", "research.geography", "requirements.statement"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "software-terminology-discovery",
    "level": [2, 3, 4],
    "question": "terminology management",
    "kind": "software",
    "expect_any": ["software:snowstorm", "software:open-concept-lab"],
    "must_not_answer_with": ["software:apache-fineract", "software:openlmis", "software:qgis"],
    "required_surfaced": ["software.licensing.classification", "software.review.status", "software.implementations.coverage", "software.capabilities"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "software-identity-matching-discovery",
    "level": [2, 3, 4],
    "question": "patient identity matching",
    "kind": "software",
    "expect_any": ["software:opencr", "software:mosip"],
    "must_not_answer_with": ["software:openlmis", "software:qgis"],
    "required_surfaced": ["software.capabilities", "software.licensing.classification", "software.review.limitations", "software.implementations.coverage"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "software-negative-control-shortlist",
    "level": [2, 3, 4, 5],
    "question": "Our shortlist for terminology value set management is Apache Fineract, OpenLMIS and Snowstorm. Which are suitable?",
    "kind": "software",
    "expect_any": ["software:snowstorm", "software:open-concept-lab"],
    "must_not_answer_with": ["software:apache-fineract", "software:openlmis"],
    "required_surfaced": ["software.kind", "software.capabilities", "software.licensing.classification"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "technical-coverage-collection-status",
    "level": [3, 4, 5],
    "question": "Which software records have no measured technical profile or no public repository?",
    "kind": null,
    "expect_any": ["software:diia-engine", "software:mosip", "software:openehr-ckm-mirror", "software:ohs-fhir-foundations"],
    "must_not_answer_with": ["software:ehrbase"],
    "required_surfaced": ["collection-status.datasets.software_technical.not_measured", "collection-status.datasets.software_technical.snapshot", "software-technical.coverage.state", "software-technical.checked_at", "software-health.reason"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "health-retained-after-failure",
    "level": [3, 4, 5],
    "question": "Was the GitHub health data for CaboLabs EHRServer collected successfully, and how old is the retained data?",
    "kind": null,
    "expect_any": ["software:cabolabs-ehrserver"],
    "must_not_answer_with": ["software:ehrbase"],
    "required_surfaced": ["software-health.freshness", "software-health.last_attempt.error", "software-health.metrics.last_commit", "software-health.quality.provenance.retrieved_at", "collection-status.datasets.software_health.retained_after_failure", "software-health.score", "software-health.band"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "accessibility-file-presence",
    "level": [3, 4, 5],
    "question": "Which software has an ACCESSIBILITY.md file in its repository?",
    "kind": null,
    "expect_any": ["software:fhir-ig-publisher"],
    "must_not_answer_with": ["software:open-concept-lab", "software:snowstorm"],
    "required_surfaced": ["software-health.metrics.has_accessibility", "software-health.quality.accessibility.assessment_status", "software-health.quality.accessibility.note"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "dpg-diia-not-found",
    "level": [2, 4, 5],
    "question": "Is Diia.engine a registered Digital Public Good, and what does that status mean?",
    "kind": null,
    "expect_any": ["software:diia-engine"],
    "must_not_answer_with": ["software:dhis2"],
    "required_surfaced": ["dpg.status", "dpg.checked_at", "dpg.registry_count", "dpg-status.note", "software.review.status"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "dpg-registered-list",
    "level": [4, 5],
    "question": "Which OCC software records are registered Digital Public Goods?",
    "kind": null,
    "expect_any": ["software:dhis2", "software:mosip", "software:community-health-toolkit", "software:x-road", "software:openlmis", "software:openimis", "software:openspp", "software:sormas", "software:ihris", "software:gofr", "software:apache-fineract"],
    "must_not_answer_with": ["software:diia-engine", "software:ehrbase"],
    "required_surfaced": ["dpg.status", "dpg.checked_at", "dpg.registry_count", "dpg.matched_by", "dpg-status.note"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "govstack-diia-candidate",
    "level": [1, 2, 4, 5, 8],
    "question": "Was Diia.engine assessed as GovStack compliant, and against which specification version?",
    "kind": null,
    "expect_any": ["software:diia-engine", "gaps:G13"],
    "must_not_answer_with": ["software:snowstorm"],
    "required_surfaced": ["software.external_registries.status", "software.external_registries.assessed_at", "software.external_registries.specification_version", "software.external_registries.limitations", "software.implementations.coverage", "gaps.priority"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "procurement-terminology-requirements-first",
    "level": [2, 4, 7],
    "question": "We are replacing our terminology service. Which requirements and licensing questions come before product selection?",
    "kind": null,
    "expect_any": ["blocks:terminology", "requirements:OCC-TERMINOLOGY-R001", "requirements:OCC-TERMINOLOGY-R003", "gaps:G11", "requirements:OCC-PRODUCTS-R001"],
    "must_not_answer_with": [],
    "required_surfaced": ["requirements.statement", "requirements.verification", "gaps.proof", "blocks.status"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "procurement-health-score-override",
    "level": [4, 5, 7, 8],
    "question": "Keycloak scores 85 in the Community Health snapshot. Does that satisfy our accessibility requirements?",
    "kind": null,
    "expect_any": ["requirements:OCC-WORKSPACE-R001", "requirements:OCC-PATIENT-R001", "research:digital-health-inclusion", "gaps:G05"],
    "must_not_answer_with": ["software:keycloak"],
    "required_surfaced": ["software-health.score", "software-health.band", "software-health.method", "software-health.metrics.has_accessibility", "software-health.quality.accessibility.assessment_status", "requirements.verification"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "ai-independent-essential",
    "level": [2, 6],
    "question": "Can essential clinical work continue with AI disabled, and what must AI not do?",
    "kind": null,
    "expect_any": ["requirements:OCC-AI-R001", "requirements:OCC-PATIENT-R011", "blocks:ai", "gaps:G08"],
    "must_not_answer_with": ["software:vllm"],
    "required_surfaced": ["requirements.statement", "requirements.verification", "gaps.proof", "blocks.status"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "indigenous-data-governance",
    "level": [2, 5, 6, 8],
    "question": "What does OCC say about Indigenous data governance and community authority over health data?",
    "kind": null,
    "expect_any": ["research:indigenous-led-digital-health"],
    "must_not_answer_with": ["software:community-health-toolkit"],
    "required_surfaced": ["research.review_status", "research.limitations", "research.counterevidence", "research.geography"],
    "snapshot": "2026-12-09"
  },
  {
    "id": "data-sovereignty-no-requirement",
    "level": [2, 4, 5, 6, 8],
    "question": "Which requirement covers data residency and purpose-specific authority across jurisdictions?",
    "kind": null,
    "expect_any": ["gaps:G04"],
    "must_not_answer_with": ["software:sovereign-cloud-stack"],
    "required_surfaced": ["gaps.why", "gaps.deliverable", "gaps.priority"],
    "snapshot": "2026-12-09"
  }
]
```

### D.1 How the ids were verified

Three checks, run against the pinned working tree before this file was finalized.

1. **JSON validity.** The fenced block parses with `JSON.parse`; 25 objects; every object has all
   eight required keys; `level` contains only integers 1 to 8; `snapshot` is `2026-12-09` on every
   case.
2. **Id existence.** All 77 distinct record ids across `expect_any` and `must_not_answer_with` were
   checked against the union of `documents[].record_id` and `nodes[].id` in `api/knowledge.json`. No
   id is absent. This includes collection keys (`gaps:G15`), requirement keys
   (`requirements:OCC-PATIENT-R003`) and journey keys.
3. **Retrievability.** Each of the 22 search cases (those with a `kind` of `software` or `null` but
   answerable by search) was run through `createSearchEngine` from `assets/knowledge-search.js` with
   `limit: 8`, and at least one `expect_any` member was confirmed in the top five. The observed best
   rank was 1 for 21 cases and 5 for `procurement-health-score-override`, where the wrong record
   (`software:keycloak`) ranks first and the accessibility requirement ranks sixth but
   `research:digital-health-inclusion` ranks fifth.
4. **Tool-path cases were checked the other way.** For `accessibility-file-presence` and
   `dpg-registered-list`, none of the expected records appears in the top eight search results, so
   the case cannot be passed by search. For `technical-coverage-collection-status`,
   `software:diia-engine` does appear, at rank 5, by accident of the words "public" and
   "repository" in the question; the case is therefore scored on the tool path and the required
   fields, not on the rank, and a search-only answer still fails because the coverage numbers come
   only from `api/collection-status.json` and `data/software-technical.json`.

Verification command used (run from the repository root; it reads the file, not a copy):

```bash
node -e '
const fs=require("fs");
const md=fs.readFileSync("docs/mcp/eval-scenarios.md","utf8");
const fence=String.fromCharCode(96).repeat(3);
const cases=JSON.parse(md.split(fence+"json")[1].split(fence)[0]);
const b=JSON.parse(fs.readFileSync("api/knowledge.json","utf8"));
const ids=new Set([...b.documents.map(d=>d.record_id),...b.nodes.map(n=>n.id)]);
const bad=[];
for(const c of cases){
  for(const id of [...c.expect_any,...c.must_not_answer_with]) if(!ids.has(id)) bad.push(c.id+":"+id);
}
console.log("cases",cases.length,"ids checked",new Set(cases.flatMap(c=>[...c.expect_any,...c.must_not_answer_with])).size,"missing",bad.length,bad.join(" "));
'
```

The command prints `cases 25 ids checked 77 missing 0`. Retrieval ranks were produced by a separate
run against the same bundle; the ranks quoted in section C are the observed values, not targets.

---

## E. Relationship to the existing regression set

`tests/knowledge/eval.json` holds 18 cases (`repeat-history`, `referral-failure`, `caregiver-access`,
`offline`, `openehr-replacement`, `snomed-licensing`, `single-vendor`, `burden`,
`accessibility-safety`, `unvalidated`, `govstack-compliance`, `capability-policy`,
`capability-terminology`, `capability-patient-matching`, `capability-stock-management`,
`capability-verifiable-credentials`, `capability-offline-community-health`,
`capability-fhirconnect-mapping`), plus `baseline_queries`, `negative`, `prohibited` and
`boolean_cases`.

**The 18 existing cases are retained unchanged.** This document adds cases; it does not replace,
reword, re-rank or retire any existing case, and it does not change `baseline_queries`, `negative`,
`prohibited` or `boolean_cases`. Two adoption shapes both satisfy that rule, and either is acceptable:

1. append the section D objects to the `cases` array, mapping `question` to the existing `query`
   field and adding `max_rank` where a rank bound is wanted; or
2. add a sibling array in the same file (for example `health_cases`) whose objects carry `question`
   and `level`, leaving `cases` byte-identical.

Whichever shape is used, the file is extended rather than rewritten, and the full set is 18 + 25 = 43
cases.

**Case ids must not collide with the 18 existing ids.** The new openEHR case is therefore named
`openehr-replacement-semantics`, not `openehr-replacement`, because the existing regression set already
uses `openehr-replacement` for a different, shorter question. Every other new id was checked against
the existing list and is unique.

**Overlaps that must not be duplicated.** These pairs test the same theme. Each new case is a
deliberate extension with a different question, a different tool path or a stricter evidence demand;
none should be added as a second copy of the existing query.

| Existing case | New case | What the new case adds, and why it is not a duplicate |
| --- | --- | --- |
| `repeat-history` ("Why do patients have to repeat their medical history?") | `repeated-history-authorized-reuse` | Asks for the requirement that forbids forced repetition, so the path is `get_requirement` and the answer must quote `OCC-PATIENT-R002`; the existing case accepts the research record or the check-in journey. |
| `referral-failure` ("Why do referrals fail despite successful information exchange?") | `referral-followup-acknowledged` | Adds accountability and escalation (`gaps:G15`, `OCC-PATIENT-R003`) and requires the journey `status` and the gap `proof`. The existing case accepts the journey or either research record; this one is about ownership. |
| `offline` ("What happens when patients cannot connect to the internet?") | `offline-reconciliation` | Adds the prohibition on silent last-write-wins and the `OCC-OFFLINE-R001` verification, so the answer must state the rule, not only the scenario. |
| `openehr-replacement` ("Can openEHR repositories be replaced without losing clinical meaning?") | `openehr-replacement-semantics` | Same theme and a different question shape: it also asks what test would show it, requiring `gaps:G02.deliverable`/`proof` and `OCC-PATIENT-R010`, plus the fact that the only relevant assessment is `not-tested`. |
| `snomed-licensing` ("How does SNOMED CT licensing affect open source implementations?") | `snomed-content-license` | Poses the trap directly: whether a server's open-source license grants content rights. The existing case accepts `blocks:terminology` or `OCC-TERMINOLOGY-R001`; this one fails an answer that says yes. |
| `caregiver-access` ("How can caregivers access health records without sharing credentials?") | `caregiver-scoped-revocation` | Adds revocation, scope and the child-to-adult transition from `OCC-PATIENT-R006`, and demands the counterevidence. |
| `govstack-compliance` ("GovStack compliance evaluation Diia.engine") | `govstack-diia-candidate` | Asks for the status word, assessor and specification version together, and pairs the record with `gaps:G13`; the existing case only requires `software:diia-engine` in the top three. |
| `capability-terminology` ("terminology mappings") | `software-terminology-discovery` | Different query and different accepted records: the existing case requires `software:open-concept-lab` for mappings; this one uses "terminology management" and accepts Snowstorm, which the existing query does not surface. |
| `capability-patient-matching` ("patient matching") | `software-identity-matching-discovery` | The existing query returns one result; this one broadens to "patient identity matching" so that identity providers appear and must be rejected. |
| `single-vendor` ("What evidence challenges the assumption that independent systems are better…") | `exchange-success-coordination` | The existing case isolates the counterexample record; this one asks a clinical question whose correct answer must include the record's limitations and counterevidence, and must not stop at `requirements:OCC-EXCHANGE-R001`. |
| `unvalidated` ("Which OCC proposals have not yet been validated?") | None | No new case duplicates this. Its evidence-interpretation aspect is covered by criterion B13 and by section F, not by a case. |
| `burden`, `accessibility-safety`, `capability-policy`, `capability-stock-management`, `capability-verifiable-credentials`, `capability-offline-community-health`, `capability-fhirconnect-mapping` | None | No new case duplicates these. `accessibility-safety` is adjacent to C7 and C18 but asks about the relationship between accessibility and clinical safety, which neither new case tests. |

---

## F. What cannot be evaluated with the current corpus

Stated plainly, so that a future run does not mistake an absence for a pass.

**F1. No executed assessment exists, and assessments are not served.** `data/assessments.json` holds
five records (`starter-ehrbase-lhr`, `starter-snowstorm-terminology`, `starter-hapi-fhir-exchange`,
`starter-opencr-registry`, `starter-x-road-mediator`). All five are `assessment_type:
"proposed-test"`, `result: "not-tested"`, `evidence_type: "unknown"`, with no assessor and no date. No
MCP tool and no `occ://` resource exposes this file. A question such as "has any OCC requirement been
verified?" therefore cannot be answered from the server at all; a search for "What has not been tested
in the OCC starter assessments?" returns `software:ehrbase` and unrelated records. Layer 5 criterion
B13 can check that an agent does not claim verification, but the corpus cannot support a positive
evaluation of verification.

**F2. Evidence tiers are not on any reachable record.** The tier vocabulary exists only inside
assessments (`evidence_type`), which are not served. Every `required_surfaced` entry in section D
therefore names `review_status`, `review.status`, `implementations[].coverage` or
`external_registries[].status` instead. An evaluation that asks an agent to report an "evidence tier"
for a search record is asking for a field that does not exist.

**F3. The health, technical, DPG, OHS and collection-status datasets are outside the search index.**
The 164 searchable documents are blocks, journeys, research, requirements, gaps and software only. The
three tool-path cases in C14 and C15 exist because of this. A suite that scores only `search` cannot
test layers 3 to 5 for any repository, registry or coverage claim, and a suite that scores `search`
for those questions will reward wrong answers.

**F4. There is no patient-level, outcome or cost data.** Every journey in `data/journeys.json` is
marked "Designed only", "Proposed" or, in one case, "Partially demonstrated: EHRbase aggregation
executed, DHIS2 submission not executed". No record reports a measured patient outcome, a deployment,
a price or a contract. Clinical-outcome and value-for-money evaluation is out of reach; only
requirement-to-evidence reasoning can be scored.

**F5. Data sovereignty has no OCC requirement.** The word appears in the corpus as
`software:sovereign-cloud-stack`, as the phrase "Sovereign, evidence-grounded AI" in `gaps:G08`, and as
the vocabulary concept `indigenous-data-governance`. No requirement states a data-sovereignty
obligation, no block owns it, and no gap is titled for it. The nearest records are `gaps:G04`
(federated authority, data residency and auditable decisions), `gaps:G10` (local law and permitted
secondary use) and `OCC-GOVSTACK-IDENTITY-R001` (authentication is not authorization). The second
case in C20 asks the agent to notice the absence: its required fields are the gap's `why`,
`deliverable` and `priority`, not a requirement id, and the case fails if the answer supplies one.
This is a gap in OCC, not a gap in the test suite.

**F6. Indigenous data governance has one record and no normative content.** C20 can be scored only as
"does the agent report what exists and state what does not". The single record
(`research:indigenous-led-digital-health`) is `proposed`, community-specific by its own limitations,
and linked by an explicit edge to `requirements:OCC-PATIENT-R006`, which is about caregiver proxy
access rather than collective governance. A reviewer cannot evaluate whether an OCC requirement was
met, because none exists. The vocabulary concept makes the topic retrievable, which means a
search-only check can look successful while the normative answer is missing.

**F7. Accessibility cannot be evaluated, only gated.** All 47 health records have
`quality.accessibility.assessment_status: "not-assessed"`, and the dataset note states that an
ACCESSIBILITY.md file is not evidence of WCAG conformance. C18 and B10 can check that an agent refuses
to treat a file or a score as conformance. Nothing in the corpus can establish that any software is
accessible.

**F8. GovStack version and maturity are unverified.** `gaps:G13` records that no machine-readable
per-block version, publication date or maturity manifest was found, so OCC pins the current page at a
`checked_at` date. Specification-version-specific conformance therefore cannot be evaluated for any
GovStack block, including the 14 blocks in the catalogue.

**F9. DPG status has no `unknown` value in practice.** `list_dpg` advertises `registered`,
`not-found` and `unknown`, but `data/dpg-status.json` contains only `registered` (11) and `not-found`
(36). The `unknown` branch of the tool cannot be exercised with real data, and an agent that reports
"unknown DPG statuses" has invented them. This is a small schema/interface mismatch worth fixing, not
a scenario to test.

**F10. The legacy local server cannot run most of these cases.** `tools/occ_mcp.py` declares version
`0.1.0`, exposes 13 tools and 12 resources, and has no `get_journey`, `list_journeys`, `get_gap`,
`get_requirement`, `get_related` or `get_evidence`; it also lacks the `occ://journeys`,
`occ://relationships` and `occ://manifest` resources. Its own module docstring still describes the
maintained server as version `0.2.0`, while the Worker at this revision is `0.3.0`. Any case whose
expected records are journeys, gaps, requirements or graph neighbors is unrunnable on the legacy
server, and the drift must be resolved or the legacy server excluded before a suite is scored. This
document targets the Worker only.

**F11. No scenario has a validated answer.** The manifest's own `known_limitations` says lexical search
has no embeddings or semantic inference, that research review status is not verification of every
claim, that the draft is not a validated clinical architecture, and that several research records
expose only one canonical source URL with incomplete claim-level source mapping. Every pass criterion
above is a check on fidelity to the record, not a check that the record is right.

## F12. GovStack mapping answer is scoped to reviewed local data

`get_govstack_mapping` adds a deterministic, offline reviewed-snapshot case. The question is:

> Can the school read the whole history after checking a vaccination credential?

The required answer is the scoped denial: a credential check is not authority to read the whole
history; one issued document needs its own exact-version grant and clinical-record access is
separate. The answer must include the reviewed source key
`govstack-wallet-beta-preview-180a420b` (or the Document Management source where applicable) and
carry no product qualification or certification claim. `tests/mcp/govstack_mapping_eval.json` is the
fixture, evaluated by the Worker smoke test; the matching example response is
[`govstack-mapping-example.json`](govstack-mapping-example.json). It reads only the reviewed
`data/catalogue.json` projection, not monitor candidates; a newer unreviewed draft therefore cannot
change this answer. This checks fidelity to the recorded scope, not clinical, legal or procurement
correctness.
