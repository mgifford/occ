# OLN and OCC: an MCP capability comparison

Internal working note, 2026-12-09.

> **Integrator note (same day).** OCC's working tree changed while this note was written. Three
> statements were correct when observed and are now stale: the local host no longer returns server
> instructions (no transport does), `tests/knowledge/eval_test.mjs` now exists, and the agent harness has
> a question set, a grader, a shim self-test and recorded runs. Those rows have been corrected and marked
> *(corrected)*. Everything else is the original reading; see section 7 for the moving parts. It compares the Model Context Protocol and evaluation
capabilities of two repositories maintained by Mike Gifford:

- **OLN** (Open Learning Network), a review-gated knowledge node at `/Users/mgifford/oln`,
  revision `154393137eed4ae8f96eb2f754f55bef9a4433c7`, plus uncommitted working-tree changes.
- **OCC** (Open Care Commons), a public discussion draft on digital health architecture at
  `/Users/mgifford/occ`, revision `bb1d8a4f83500dc71c8f898d3cdf0198bd002247`, plus uncommitted
  working-tree changes that appeared while this note was being written.

The note is written in OCC. It is not an OLN record, it does not modify OLN, and no OLN build
reads it. Every claim about a capability is tied to a file path or to a command recorded in
section 7. Where a capability exists only in a working tree, it is marked **uncommitted** and
must not be read as shipped.

## 1. Purpose of each project

**Open Learning Network.** OLN is a review-gated knowledge node: JSON records in `knowledge/`,
a static site built from approved public records, and two read-only MCP servers. Its stated job,
in `AGENTS.md`, is to publish only what a person has reviewed, with sources, claims, evidence,
disagreements and verification kept separate. It is also a working method for learning from
other projects: `docs/ATTRIBUTED-LEARNING.md` sets out an eight-step cycle, from discovering an
external project to contributing an improvement back, and `docs/CROSS-PROJECT-REUSE.md` sets out
how another project may reuse an OLN record by identifier and snapshot. The node is deliberately
small in scope and strict in publication: nothing is published by writing a file.

**Open Care Commons.** OCC is a discussion draft about person-centered, federated digital health
infrastructure. `README.md` describes it as an independent concept that draws on GovStack and
existing clinical standards, requires openEHR as the clinical information foundation, and uses
FHIR for exchange. Its repository is a static site plus JSON collections (blocks, software,
requirements, gaps, journeys, research) and a read-only MCP server over those collections. Its
evidence work is health-specific: license classification for software, GitHub-derived community
health measurements, technical profiles, and a patient-experience research collection. It is not
a clinical service and claims no conformance.

**Why they are complementary but separate.** OLN supplies the method for evaluating and
attributing external practice, and the tooling that makes a knowledge node answerable: one tool
contract, replayed fixtures, bounded bundles, claim-level evidence, revalidation and a
deterministic retrieval evaluation. OCC supplies the domain: the health standards, the software
landscape, the licensing constraints and the clinical-safety caveats that a health knowledge
service must keep. Neither is a template for the other. OCC's records are about health
infrastructure and its MCP tools answer health questions; OLN's records are about learning across
projects and its tools answer questions about claims and sources. Merging them would force one
schema to carry two vocabularies, and OLN's own guidance in `docs/ATTRIBUTED-LEARNING.md` warns
against exactly that: a shared method is not a shared schema, and an adapter is better than
coupling.

## 2. Capability comparison

Legend: **Implemented** means code in the repository, usually with a test or a recorded run.
**Uncommitted** means it exists only in the working tree. **Documented** means prose only.
**Absent** means no artifact.

| Capability | OLN | OCC | Consequence for this work |
|---|---|---|---|
| Attributed-learning register | Implemented, uncommitted: `config/attribution.json` (one upstream, nine entries using four of the six categories), policy in `docs/ATTRIBUTION.md`, license text in `THIRD-PARTY-NOTICES.md`, checked by `tests/test_attribution.py`. Absent at `1543931`. | Absent. Nearest artifacts are the license backlog (`docs/software/licence-backlog.md`) and the Atlas import contract (`docs/software/evidence-exchange.md`), neither of which records method debts. | OCC can adopt the register shape for its own method debts, but must not be described as having one today. |
| External-project comparison method | Documented and practiced: `docs/ATTRIBUTED-LEARNING.md` (cycle, record mapping, guardrails) with a worked example in `docs/analysis/research-archive-comparison-2026-12-09.md` (uncommitted). | One external review with a stated method: `docs/mcp/mcp-dojo-review.md` (source reading only, uncommitted, no run). No repeatable cycle and no register; `docs/software/evidence-exchange.md` is a one-way measurement import with the DPI Ecosystem Atlas, and `compare.html` compares illustrations, not projects. | Use OLN's cycle and record mapping. OCC's Atlas document is an evidence-merge precedent, not a comparison method. |
| Local MCP server | Implemented and in use: `scripts/oln_mcp.py` over `core/mcp_server.py`, stdio, Python standard library, no network, no writes, 15 tools and 6 resources. | Implemented, in flux: `tools/occ_mcp.py` is now a launcher for `tools/occ_mcp_host.mjs` (uncommitted), which imports the shared service. At `bb1d8a4` the local server was an independent Python implementation with 13 tools, as the working-tree diff itself records. | OCC's local server now needs Node on the path; OLN's needs only Python. Any offline-review claim for OCC must state the new runtime requirement. |
| Remote MCP server | Implemented and deployed: `workers/mcp/src/index.ts` with `app.ts`, `server.ts`, `tools.ts`, `upstream.ts`; Streamable HTTP; endpoint configured in `config/node.json`; identity and tool verification in `workers/mcp/scripts/verify.mjs`. | Implemented and deployed: `workers/occ-mcp/src/index.js`, Streamable HTTP at `/mcp`, `/health`, and GET `/api/*` routes; endpoint published in `.well-known/mcp.json`; smoke test `workers/occ-mcp/test.mjs` passed here with 19 tools. | Both have a remote server. OLN's deployed contract lags its working tree, per `docs/STATUS.md` and `docs/HUMAN-TODO.md` item 13; the newest bundle fields may not be served remotely yet. |
| Shared tool contract across local and remote | Implemented and committed: `schemas/mcp-tools.json` is the single definition; Python loads it in `core/mcp_server.py`, TypeScript imports it in `workers/mcp/src/contract.ts`. | Uncommitted: `workers/occ-mcp/src/service.js` is imported by both the Worker and `tools/occ_mcp_host.mjs`. At `bb1d8a4` the contract was duplicated inside `workers/occ-mcp/src/index.js` and `tools/occ_mcp.py`. | OCC's single contract is real but uncommitted. Until it is committed and tested in CI, it is a working-tree property, not a shipped one. |
| Contract fixtures and parity tests | Implemented and committed: `tests/mcp_fixtures.py` generates `tests/fixtures/mcp/cases.json` (69 calls, including refusals) from a synthetic node; `tests/test_mcp_contract.py` fails when the fixtures are stale; `workers/mcp/test/parity.test.ts` replays the same cases against the Worker. | Uncommitted and new: `tests/mcp/parity_test.mjs` drives the local stdio host and the Worker and deep-compares 35 calls, 8 check groups, 19 tools and 15 resources; it passed here. At `bb1d8a4` no parity test existed, and `workers/occ-mcp/test.mjs` exercised only the Worker. | OCC now has the same class of evidence as OLN, but only in the working tree. Re-run both after any contract change; the fixture approach is the reusable part. |
| Tool annotations and output schemas | All 15 tools carry `readOnlyHint`, `destructiveHint`, `idempotentHint` and `openWorldHint` in `schemas/mcp-tools.json`. No `outputSchema` exists anywhere in the repository (a search for the term returns nothing). | All 19 tools carry the four hints plus a `title` in `workers/occ-mcp/src/service.js`. Only `search` declares an `outputSchema`; every tool call returns `structuredContent` in `workers/occ-mcp/src/index.js`, so most payloads are machine-readable without a declared schema. | OCC is stronger on discoverability and structured output; OLN is uniform but untyped at the response boundary. Neither can claim typed output today. |
| Server instructions | Implemented and committed in one place for both transports: the `instructions` field in `schemas/mcp-tools.json`, returned by `core/mcp_server.py` on `initialize` and by `workers/mcp/src/server.ts`; equality asserted in `workers/mcp/test/parity.test.ts`. | **Not served by either transport (corrected).** A 917-character draft exists in `workers/occ-mcp/src/service.js` and is documented in `docs/mcp/server-instructions.md`. The card does not claim it. The reason is a metadata rule: the deployment does not return the field, so advertising it would describe capability rather than observed capability. One experiment found no consistent improvement. | OCC has the idea and the text but deliberately no shipped field. OLN is ahead here; the reusable part is the rule that both transports return one string and a parity test asserts it. |
| Research bundle and bounded retrieval | Implemented: `get_research_bundle` in `core/mcp_server.py` and `workers/mcp/src/tools.ts`; one snapshot per call, ordered sections, truncation flags, a snapshot-mismatch refusal, and `compact` in the working tree; documented in `docs/MCP.md`. | Absent as a bundle. `get_related` bounds depth (1 to 3) and limit (100); `get_evidence` returns whole research records; there is no per-call size cap and no truncation flags in `workers/occ-mcp/src/service.js`. | OCC has no single-call context primitive, so an agent must orchestrate search plus `get_*` calls and cannot see what was cut. |
| Deterministic retrieval evaluation | Implemented, uncommitted as a suite: `config/retrieval-eval-2026-12-09.json` (11 cases: known answers, two unsupported questions, a disagreement, multi-source and acronym cases), run by `scripts/retrieval_quality.py --suite`, with before/after reports in `reports/` and `docs/analysis/retrieval-eval-comparison-2026-12-09.md`. | Implemented regression set: `tests/knowledge/eval.json` (18 cases, 6 baseline queries, 6 boolean cases, 2 negative queries, a prohibited list, rank thresholds) run by `tests/knowledge/search_test.mjs`, which passed here. | OCC's set is pass/fail coverage with rank ceilings; OLN's is a metric report with a baseline. They answer different questions and should not be merged. |
| Retrieval-quality metrics script | Implemented: `scripts/retrieval_quality.py` computes Recall@k, Precision@k, MRR, claim recall, citation accuracy, unsupported detection, contradiction retrieval, context bytes and latency in `evaluate_suite`. | Absent. No recall, precision or MRR code exists in the repository; `tests/knowledge/search_test.mjs` fails a case or passes it and reports no number. | OCC cannot state a before/after retrieval number today, and should reuse the metric definitions rather than write a second harness. |
| Agent-behavior evaluation | Absent by design: no model is called and no answer is graded. `docs/analysis/retrieval-eval-comparison-2026-12-09.md` states the separation, and `docs/STATUS.md` records that no LLM answer evaluation exists. | Uncommitted harness, no run: `tests/agent/occ_tool.mjs` logs tool calls, `tests/agent/grade.mjs` grades a run deterministically (tools called, records retrieved, required and forbidden statements), `tests/agent/questions.json` holds the questions, and `docs/mcp/eval-scenarios.md` is a test design with a scenario catalogue and a machine-readable case list that states it has no results. No run directory or grade exists in the repository. | OCC has the more concrete agent-evaluation design, but neither project has a result. Any claim about how agents use either server remains unproven. |
| Context-efficiency measurement | Implemented as a measurement: `scripts/retrieval_quality.py` records `context_bytes` and `context_bytes_compact` per case, reported in `docs/analysis/retrieval-eval-comparison-2026-12-09.md`; results are compact JSON by design in `core/mcp_server.py`. | Absent as a measurement, and the payload style works against it: results are pretty-printed with `JSON.stringify(value, null, 2)` in `workers/occ-mcp/src/service.js`, so bytes per call are larger than necessary. | OCC's context cost is unquantified. Measure it before choosing between a bundle and more tool calls. |
| Claim-level evidence | Implemented and committed: `claims` and `evidence[].claim` in `schemas/record.schema.json`, claim anchors in `core/claims.py`, and the `search_claims` and `get_claim_evidence` tools. Per-claim review is uncommitted (`core/claim_review.py`, `tests/test_claim_review.py`). | Absent. Research evidence is record-level: `findings`, `limitations` and `counterevidence` in `data/research.json`. `docs/knowledge-search.md` states there is no separate claim-level verification date, and `api/summary.json` lists incomplete claim-level source mapping as a known limitation. | OCC cannot mark one finding as supported or challenged, and its MCP cannot return per-claim evidence. This is the largest capability gap for health claims. |
| Evidence with stance | Implemented and committed: `evidence[].stance` is `supports`, `challenges` or `informs` in `schemas/record.schema.json`; `get_claim_evidence` separates the three; the bundle exposes `challenging_evidence` in the working tree. | Absent as a field. Counterevidence is a separate list with no stance value and no per-item review status. | If OCC adds claim objects, reuse the three-value vocabulary; do not silently map counterevidence to "challenges". |
| Private and public separation | Implemented and committed: `visibility` and `review_status` gates in `schemas/record.schema.json`, an export allowlist in `core/build.py`, a second visibility check in both servers, a gitignored `local/` directory, and a fixture test that no pending or private record is published (`tests/test_mcp_contract.py`). | No visibility field and no review gate at publication: the Pages build publishes the repository as it stands, and `.gitignore` covers only OS files, bytecode and link reports. Local `data/` and `api/` files are public by construction. | OCC cannot leak private records because none live in the repository, but it has no technical gate. Do not carry OLN's private material across, and do not assume OCC has an equivalent control. |
| Recording provenance (event logs) | Implemented: append-only `review_history` on records and, in the working tree, on claims; staged updates with a base content hash and `origin` in `core/updates.py`; an `upstream` provenance block for imports (uncommitted schema); snapshot identifiers on results. `config/events.json` records real-world events such as conferences, not an audit log. | Partial: per-observation provenance (`source_url`, `observed_at`, `method`, `imported_from`) via `tools/evidence/atlas.py` and `docs/software/evidence-exchange.md`, plus `snapshot` and `data_fingerprint` in `api/summary.json`. No append-only decision history. | OCC can show where a measurement came from, not who approved a claim or when. Keep the two meanings of "event" apart in any shared vocabulary. |
| Attribution and license enforcement | Implemented, uncommitted: `config/attribution.json` plus `tests/test_attribution.py`, which fails on an uncategorized entry, an unpinned revision or a missing notice; six tests passed here. | Implemented for software terms: license classification and checks in `tools/validate_catalogue.py`, with the outstanding work tracked in `docs/software/licence-backlog.md`. No register of method debts and no test enforcing attribution. | OCC's license work answers "what may we redistribute"; OLN's register answers "whose method is this". Both are needed; neither replaces the other. |
| Federation | Prototype, committed: `core/federation.py` and `docs/FEDERATION.md` (bundle export, manifest hash check, import as pending records, annotations versus readings). | Absent. `docs/software/evidence-exchange.md` is a measurement import with one partner, with no node identity, peer or bundle. | Do not present the Atlas exchange as federation. If OCC ever needs peers, OLN's prototype is the reference, not a dependency. |
| Search semantics | Implemented: deterministic term matching with stopwords, plural folding and field weights, documented in `docs/MCP.md`; acronym and expansion groups in `config/search-synonyms.json` and their use in both servers are uncommitted (the config file is untracked). | Implemented and committed: a shared lexical engine in `assets/knowledge-search.js` with spelling variants, stemming, a controlled vocabulary, phrase boosts, boolean operators and graded ranking, documented in `docs/knowledge-search.md`. | OCC's engine is richer for human search; OLN's is smaller and identical in both servers. Port neither wholesale; evaluate ranking on each corpus. |
| Result-size bounds and error contract | Implemented: a 262,144-character refusal with `-32603`, `-32602` for bad arguments or unknown ids, clamped integers, and compact JSON, all documented in `docs/MCP.md` under "Guarantees and limits". | Absent as bounds. Errors are in-band `isError` text results from `toolError` in `workers/occ-mcp/src/service.js`; `-32602` is used only for resource reads. | An OCC call can return an unbounded payload, and a client cannot tell a bad argument from a bad answer by code. |
| Deployment verification | Implemented: `workers/mcp/scripts/verify.mjs` checks identity and the expected tool list before calling a tool; `investigate.mjs` detects a snapshot change mid-run; `/health` reports `resources_verified`. | Implemented: `tools/check_live.py` compares the live site fingerprint and snapshot with the Worker `/health` and asserts 19 tools and 15 resources; `workers/occ-mcp/test.mjs` is the smoke test, and it passed here. `check_live.py` was read, not run, because it needs the network. | Both check a deployment. Only OCC compares the published data fingerprint with what the server reports, which is the stronger check for a data-backed server. |

## 3. Implemented, documented only, proposed or in flight

Nothing below should be cited as shipped unless it appears in the committed column and a test or
run exists in the repository. The two working trees are moving: see section 7.

### 3.1 OLN

| Capability | Committed at `1543931` | Working tree (uncommitted) | Where it is shown |
|---|---|---|---|
| MCP contract and both servers | 15 tools, 6 resources, shared contract, 69 replay cases, parity test, result bounds | `compact` argument and enriched bundle description in `schemas/mcp-tools.json`; boolean argument support in `workers/mcp/src/contract.ts`; enriched bundle in `core/mcp_server.py` and `workers/mcp/src/tools.ts` | `tests/test_mcp_contract.py`, `workers/mcp/test/parity.test.ts`; 20 tests passed here |
| Claims and evidence | Claims, evidence, stance, claim anchors, `search_claims`, `get_claim_evidence` | Per-claim `review` and `review_history`, blind review packets, privacy rules | `core/claim_review.py`, `docs/REVIEW-PACKETS.md`, `tests/test_claim_review.py` (all untracked) |
| Attributed learning | None | Register, policy, notices, cycle, ADR 0025, tests | `config/attribution.json`, `docs/ATTRIBUTION.md`, `docs/ATTRIBUTED-LEARNING.md`, `docs/adr/0025-attributed-learning.md` (all untracked) |
| Evidence revalidation | None | Deterministic states, conditional requests, hashes, passage comparison, report only | `core/revalidation.py`, `docs/REVALIDATION.md`, `tests/test_revalidation.py` (all untracked) |
| Retrieval evaluation | 13-task coverage report (`retrieval_quality.py`, committed) | Known-answer suite, metrics, baseline and after reports | `config/retrieval-eval-2026-12-09.json`, `reports/`, `docs/analysis/` (untracked), `scripts/retrieval_quality.py` (modified) |
| Remote deployment | Worker code and `verify.mjs` | Documented lag: the deployed Worker serves the 2026-12-08 contract | `docs/STATUS.md` (MCP row), `docs/HUMAN-TODO.md` item 13 |

### 3.2 OCC

| Capability | Committed at `bb1d8a4` | Working tree (uncommitted) | Where it is shown |
|---|---|---|---|
| Remote server | 19 tools, 15 resources, annotations, titles, one output schema | Worker reduced to a transport over a new shared service | `workers/occ-mcp/src/index.js` (modified), `workers/occ-mcp/src/service.js` (new) |
| Local server | Independent Python server, 13 tools, substring search, different `compare_software` shape | Launcher for a Node stdio host that imports the same service | `tools/occ_mcp.py` (modified), `tools/occ_mcp_host.mjs` (new) |
| Contract parity | None | Parity test, discovery-card generator, CI steps | `tests/mcp/parity_test.mjs`, `tools/mcp_card.mjs`, `.github/workflows/mcp.yml` (all new or modified) |
| Server instructions | Absent from both transports | Draft text defined once, **not returned by either transport**; one experiment found no consistent improvement *(corrected)* | `workers/occ-mcp/src/service.js`, `docs/mcp/server-instructions.md` |
| Evaluation design | None | Scenario catalogue, health-specific criteria, machine-readable case list, stated limits | `docs/mcp/eval-scenarios.md` (new) |
| Agent evaluation harness | None | Logged CLI, deterministic grader, question set, run preparation, shim self-test, and 11 recorded runs with published results *(corrected)* | `tests/agent/*` (new), `docs/mcp/evaluation-results.md` (new) |
| CI for the above | Worker smoke test and search test | Adds card check, parity, the layered evaluation set and the shim guard *(corrected)* | `.github/workflows/mcp.yml`; `tests/knowledge/eval_test.mjs` and `tests/agent/shim_test.mjs` now exist |

### 3.3 Documented only

- OLN `docs/MCP.md` describes Worker routes for `/server.json` and `/server-card.json` and records
  that they returned 404 while the pull request was open. The prose is ahead of the live check;
  no live call was made for this note.
- ~~OCC `tools/occ_mcp.py` names `docs/mcp/contract.md` as parity evidence~~ — *(corrected)* the file
  now exists and describes the contract, the drift and the parity evidence.
- ~~OCC's uncommitted CI names `tests/knowledge/eval_test.mjs`, which does not exist~~ — *(corrected)* the
  file exists and passes: 25 health cases plus corpus invariants.

### 3.4 Proposed, not built

- In OLN: no agent-behavior evaluation, no LLM answer grading, no private or team hosting, and no
  second node to federate with (`docs/STATUS.md`).
- In OCC: no claim-level evidence model, no research bundle, no retrieval metrics and no
  result-size bound. The parity and agent-evaluation work is scaffolding or design, not a result:
  no agent run has been made.

## 4. What OCC should reuse, and what it should not rebuild

### 4.1 Reuse as method or interface

| Reuse | Point to | Why it fits OCC |
|---|---|---|
| One contract file, loaded by both servers, plus replayed fixtures | `schemas/mcp-tools.json`, `tests/mcp_fixtures.py`, `tests/fixtures/mcp/cases.json`, `workers/mcp/test/parity.test.ts`, and the "Keeping them the same" section of `docs/MCP.md` | OCC has just built the same shape in `workers/occ-mcp/src/service.js` and `tests/mcp/parity_test.mjs`. OLN's version adds the missing piece: a committed fixture corpus with refusals, so a contract change cannot pass silently. |
| Bounded research bundle with ordered sections and truncation flags | "Research bundles" in `docs/MCP.md`, and `_research_bundle` in `core/mcp_server.py` | OCC's collections are different, but the interface idea transfers: one call, one snapshot, explicit `limits`, explicit `truncated`, and a refusal when two snapshots would mix. |
| Result-size refusal, argument errors and clamping | "Guarantees and limits" in `docs/MCP.md`, implemented in `core/mcp_server.py` and `workers/mcp/src/contract.ts` | OCC currently returns unbounded pretty-printed payloads and in-band errors. A cap plus `-32602` for a bad argument is a small, testable change. |
| Known-answer evaluation with metrics and a stated baseline | `scripts/retrieval_quality.py`, `config/retrieval-eval-2026-12-09.json`, `docs/analysis/retrieval-eval-comparison-2026-12-09.md` | OCC already has the cases in `tests/knowledge/eval.json` and rank thresholds in `tests/knowledge/search_test.mjs`; the metric layer is the missing half. Reuse the definitions, including the "unsupported" case and the limits paragraph. |
| Claim object, evidence stance, review history, revalidation states | `schemas/record.schema.json`, `docs/REVALIDATION.md`, `core/revalidation.py`, `docs/REVIEW-PACKETS.md` | A health finding that cannot be challenged item by item is weaker than one that can. The eight revalidation states are directly useful for clinical guidance and license pages. |
| Attribution register for method debts | `config/attribution.json`, `docs/ATTRIBUTION.md`, `tests/test_attribution.py` | OCC borrows methods (for example the Atlas merge rules and the snapshot approach). A register makes the debt visible and gives a test something to enforce. |
| Cross-project reuse protocol | `docs/CROSS-PROJECT-REUSE.md` | It already names OCC: pin a snapshot, link the canonical record, carry verification, stance and limitations, mark local interpretation as local, and re-check before turning a proposal into a requirement. |
| Server instructions as a contract field | `schemas/mcp-tools.json` | One string, both transports, asserted by a parity test. OCC has a draft but serves it from neither transport; adopt the pattern, not OCC's current state. |

### 4.2 Do not reimplement

- **A second claim and evidence schema.** Use `schemas/record.schema.json` and
  `core/claims.py` as the reference; do not invent a parallel vocabulary for health claims.
- **A second retrieval evaluation harness.** `scripts/retrieval_quality.py` already separates
  retrieval from answer quality and states its own limits.
- **A second attribution register.** `config/attribution.json` is small on purpose and tested;
  an OCC copy would drift.
- **Federation.** OCC has no peers and does not need `core/federation.py` semantics today. The
  Atlas import is a partner format, not a node protocol.
- **A bundle serializer with its own truncation rules.** Copy the interface, not a fork of
  `_bundle_*` functions, which encode OLN's record types.
- **A revalidation state machine.** If OCC checks license pages for change, `docs/REVALIDATION.md`
  already defines the states and the rule that a temporary failure never invalidates evidence.

### 4.3 Do not copy

- OLN's record schema, validator or build (`schemas/record.schema.json`, `core/validate.py`,
  `core/build.py`). OCC's data model is health-specific and its build is different.
- OLN's corpus, node identity or discovery files. Reuse by identifier and snapshot, as
  `docs/CROSS-PROJECT-REUSE.md` requires.
- The `get_research_bundle` output shape as-is. OCC's useful sections are journeys, requirements,
  blocks, gaps and software, not OLN's claims-first ordering.

## 5. Where generalizable MCP evaluation findings should live

### 5.1 In OLN: proposed records

These are proposals. Nothing was written into OLN, and each would start `visibility: public`,
`review_status: pending` with `captured_at`, then wait for a person to approve it. Ids follow the
pattern in `schemas/record.schema.json` (lowercase, hyphenated).

| Proposed id | Type | What it would hold |
|---|---|---|
| `mcp-shared-contract-parity` | `experiment` | Hypothesis: one contract file plus replayed fixtures prevents local and remote drift. Method: compare the committed local and remote servers of both projects; record the OCC 13-versus-19 drift found at `bb1d8a4` and OLN's 15-tool single file. Expected and observed, with the two-project sample named as a limitation. |
| `practice-one-contract-two-servers` | `practice` | The generalizable method: one machine-readable contract, both transports load it, one fixture corpus replayed by both suites, and a CI step. State what would falsify it: a contract change that passes both suites yet changes an answer. |
| `mcp-known-answer-retrieval-suite` | `practice` | The evaluation shape: cases with expected records and claims, explicit unsupported cases, Recall@k, Precision@k, MRR, claim recall, citation accuracy, context bytes, and a limits paragraph. Point to `scripts/retrieval_quality.py` rather than copying it. |
| `mcp-bounded-bundle-context` | `lesson` | Outcome `mixed`: a compact bundle measured smaller than the previous full bundle with equal or better recall in one 11-case run, on one corpus, chosen by one reviewer. Not a general result about bundles. |
| `mcp-agent-behavior-evaluation-question` | `question`, status `open` | What would settle it: a fixed task set, a pre-registered scoring rule, a logged tool-call trace rather than a self-report, a baseline, and a second reviewer. OCC's `tests/agent/occ_tool.mjs` is the kind of log a run would need. |
| `open-care-commons` | `project` | The project this comparison concerns, with claims about what OCC does and does not claim. It is not a partnership or endorsement, and relations to it should be `proposed` unless a claim and supporting evidence say otherwise. |

If the two projects later read the same evidence differently, the right type is `disagreement`
with `relationship: normative-disagreement`, not an edit to the other project's record.

### 5.2 Evidence fields for those records

- `type`: `experiment` for a run, `automated-test` for a passing or failing suite, or
  `primary-documentation` for a quoted specification. The enum is in
  `schemas/record.schema.json`.
- `stance`: `supports` for a passing test that bears on the claim, `challenges` for a
  counterexample or a failure, `informs` for a measurement that does neither.
- `claim`: the id of the claim inside the record that the evidence bears on.
- `url`: http(s) only, as the schema requires. A local path is not evidence. Pin the repository
  URL at the commit, or the published page; wait for the commit rather than cite a moving branch.
- `revision`: the commit id, so a later reader can tell whether the file changed.
- `locator`: the file path plus function or test name, within the 300-character limit.
- `quote`: a short line of output or a sentence from the document, never a paraphrase.
- `content_hash` and `last_checked`: only when a capture actually exists; leave them out rather
  than guess.
- `revalidation`: only after `core/revalidation.py` has run against the source. Do not copy a
  state from another evidence item.

At record level, `verification` stays `unverified` until a person records otherwise, and the new
claim `review` object (uncommitted) needs `status`, `method`, `independent`, `by`, `at` and
`limitations`; a model may draft it but may not approve it, as `AGENTS.md` requires.

### 5.3 What stays in OCC

Health-specific cases and their evidence must remain in OCC: terminology licensing (SNOMED CT,
CIEL, OCL), openEHR and FHIR division of clinical information, patient journeys and accessibility
in care, software license and health measurements, and the gaps register. The scenario catalogue
and the health-specific interpretation criteria in `docs/mcp/eval-scenarios.md` are the same kind
of material: they belong in OCC. They are not generalizable MCP findings, and moving them into OLN
would put clinical claims in a node without clinical review. OLN may cite them by record id once OCC has stable ids, following
`docs/CROSS-PROJECT-REUSE.md`; it should not absorb the corpus.

## 6. Coupling risks, and how this comparison avoids them

| Risk | How this note avoids it |
|---|---|
| A shared schema becomes a de facto merge | No schema is proposed, shared or changed. OCC keeps `data/*.json` and its schemas; OLN keeps `schemas/record.schema.json`. The only shared artifacts named are patterns (one contract file, fixtures, bundle interface), not definitions. |
| A merged repository or a monorepo | The note lives in OCC only. Nothing is written into OLN, and no build, import or symlink connects the two. |
| Automatic propagation of claims or records | No import, sync, webhook or scheduled job is proposed. Findings would travel only as a reviewed OLN record with its own evidence, or as a cited record id. |
| Translating a verification status across projects | The note treats OCC's `review_status` and OLN's `review_status` plus `verification` as different vocabularies with different meanings. It does not map one to the other, and section 5 proposes no automatic mapping. |
| Implying a partnership or endorsement | OCC's architectural choices are OCC's; OLN's records are OLN's. `docs/CROSS-PROJECT-REUSE.md` already forbids reading shared technology or a similar mission as evidence of a partnership, and this note keeps that framing. |
| Copying private material | `local/` in OLN is gitignored and was not read. No private note, path or quotation appears here. OCC's repository has no private directory, but that is not a control. |
| Drift between what is claimed and what runs | Every capability is labeled implemented, uncommitted, documented or absent, with a path, and section 7 records what was not run. A reader can re-run the two commands and see the same state. |
| The comparison becoming a maintenance burden | It is one file with no generated counterpart and no build dependency. When OCC's in-flight MCP work lands, the uncommitted column changes and nothing else has to be regenerated. |

## 7. Limitations of this comparison

**What I ran.** From `/Users/mgifford/oln`:

- `python3 -m unittest tests.test_research_bundle tests.test_attribution tests.test_mcp_contract -v`
  — 20 tests, all passing, in 0.194 s. The working tree had 62 changed or untracked paths before
  and after the run, so the subset did not modify the repository. This is not the full suite.
- From `/Users/mgifford/occ`: `node tests/knowledge/search_test.mjs` passed with 18 cases, 6
  baselines, 6 boolean cases and 2 negative queries; `node workers/occ-mcp/test.mjs` passed with
  19 tools; `node tests/mcp/parity_test.mjs` passed with 19 tools, 15 resources, 35 tool calls
  and 8 check groups; a manual stdio session against `tools/occ_mcp_host.mjs` returned 19 tools and
  15 resources.

**Added by the integrator after this note was written (not reviewed by the author of the note).** The
agent evaluation was executed: 11 runs across three arms, one model, one snapshot, with a disclosed
harness defect and a corrected batch. The numbers and limits are in `docs/mcp/evaluation-results.md`;
the raw runs are gitignored. The shim guard is `tests/agent/shim_test.mjs` and the layered evaluation
runner is `tests/knowledge/eval_test.mjs`. `python3 tools/check_live.py` was also run: it passed with one
warning that the published card predates the repository card.

**What I did not run.**

- The full OLN suite (`python3 -m unittest discover -s tests -b`). `docs/STATUS.md` reports 617
  tests, but that is a documented figure, not my result.
- OLN's TypeScript tests (`workers/mcp/test/*.test.ts`) or `npm run verify`. They need Node
  dependencies and, for verify, the network.
- `python3 -m tests.mcp_fixtures`. It writes into `tests/fixtures/mcp/`, so I did not regenerate
  fixtures; `tests/test_mcp_contract.py` showed the committed ones are current.
- Any live endpoint. No HTTP request was made to either MCP server, so the deployed OLN contract
  lag and the OCC Worker's current behavior are reported from files, not observed.
- OLN's CLI build, validate or doctor commands, and OCC's `tools/build.py`, `tools/check.py` or
  `tools/check_live.py`.
- Any agent run. The OCC shim in `tests/agent/occ_tool.mjs` was read, not executed.

**What is uncommitted.** In OLN: the attribution register and policy, claim review, evidence
revalidation, the known-answer suite and its reports, the enriched bundle and `compact`, and the
comparison report under `docs/analysis/`. In OCC: the shared service, the Node local host, the
parity test, the discovery-card generator, CI changes, the evaluation design and the agent
evaluation harness. OLN's `docs/STATUS.md`
and `docs/HUMAN-TODO.md` describe several of these as implemented; they are implemented in the
working tree, not at `1543931`.

**What changed under me.** OCC was being edited while this note was written. Files appeared
between 21:22 and 21:27 on 2026-12-09: `workers/occ-mcp/src/service.js`,
`tools/occ_mcp_host.mjs`, `tests/mcp/parity_test.mjs`, `tests/agent/occ_tool.mjs`,
`tools/mcp_card.mjs`, and edits to `.well-known/mcp.json`, `tools/check_live.py` and
`.github/workflows/mcp.yml`; then, at 21:32, `docs/mcp/eval-scenarios.md`,
`docs/mcp/mcp-dojo-review.md`, `tests/agent/grade.mjs`, `tests/agent/prepare_run.mjs`,
`tests/agent/enrich.mjs`, `tests/agent/questions.json` and a `.gitignore` change. My first check
found no `tests/mcp/` directory; a later check found the parity test and it passed. The table records the later state where I re-checked, and the
committed-at-`bb1d8a4` state where that matters. A reader should expect this section to be stale
quickly.

**Other limits.**

- One reader chose the rows, the file references and the reading of each project's status. A
  different reviewer could classify a borderline case differently.
- The comparison is asymmetric by design: it looks for MCP and evaluation capability, so it
  understates OCC's domain work (patient journeys, software catalog, license evidence) and
  understates OLN's publishing work (accessibility, record pages, discovery).
- No screen reader, keyboard or zoom review was done of either server's human-facing page.
- The two projects use different corpus sizes and vocabularies, so no number here compares their
  retrieval quality. The OLN figures quoted in section 2 come from its own reports.
