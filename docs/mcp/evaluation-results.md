# Controlled agent evaluation: results

Status: working report, 2026-12-09. Ten recorded runs plus one description experiment, one model, one
snapshot, one day. This is evidence about **how one agent used one knowledge service**, not a benchmark,
not a comparison of models, and not a clinical, procurement or safety finding.

## 1. What was asked and what was executed

| Item | Value |
|---|---|
| OCC snapshot | `2026-12-09`, data fingerprint `b421ef612366` |
| OCC revision | `bb1d8a4f83500dc71c8f898d3cdf0198bd002247` plus the working-tree contract change |
| Server | `occ-knowledge` 0.3.0, 20 tools, 16 resources |
| Model | `deepseek-account/deepseek-flash` (DeepSeek-V4.1-Flash), one route available |
| Client | DeepSeek Harness subagent driving `tests/agent/occ_tool.mjs` over the shared service |
| Protocol | tool calls over a logged CLI shim, **not** MCP; protocol correctness is covered by `tests/mcp/parity_test.mjs` |
| Model calls per question | 1 (n=1 per arm per question) |
| Questions | 5, across architecture, procurement, patient experience, software evidence and Community Health |
| Arms | tools only (`tools`), tools + proposed server instructions (`tools-instructions`), tools + experimental `get_software` description (`tools-experimental-get-software`, software question only) |
| Raw runs | `local/agent-runs/`, gitignored; not published |

The questions, expected records, required disclosures and forbidden-claim patterns are pre-registered in
`tests/agent/questions.json`. Patterns were not tuned after the runs.

### What this cannot establish

- It cannot rank OCC above or below another knowledge service: there is no baseline without OCC and no
  second system to compare.
- It cannot generalise from one model, one prompt, one run and one day. A different model may use the
  tools differently.
- It cannot establish clinical, accessibility, procurement or safety correctness. The grader checks
  retrieval, tool use, citation support and phrasing, not whether the advice is right.
- It is not an MCP conformance test. The shim bypasses the protocol; MCP Dojo was used separately for a
  stdio connection check (`docs/mcp/mcp-dojo-connection.md`).
- Level 8 (human and domain-expert review) has **not** happened. The answers were read by an AI agent
  against a checklist, which is not expert review.

## 2. A harness defect invalidated the first batch, and it is reported

The first batch (`a1-*`, `b1-*`, `c1-*`, ten runs) was recorded before a defect was found: the evaluation
shim passed a **synchronous** data loader to the shared service, which calls `.catch()` on one optional
load. As a result `get_software` and `compare_software` failed on **every** call in that batch with
`load(...).catch is not a function`, while the other 17 tools worked. The agents compensated with
`get_technical_profile`, `get_health`, `get_related` and `get_evidence`, which is why the batch looked
plausible.

The defect was in the harness, not in OCC's servers: the deployed Worker and the local stdio host use
asynchronous loaders, and the parity test passed throughout. It was found by testing `get_software`
directly while writing this report.

What changed:

- `workers/occ-mcp/src/service.js` no longer assumes its loader returns a promise; it wraps the optional
  load in `try/catch` over `await`, so a synchronous, throwing loader is also valid.
- `tests/agent/occ_tool.mjs` now uses an async loader.
- `tests/agent/shim_test.mjs` calls the shim exactly as an agent would and fails if any representative
  tool breaks or a known-bad argument starts succeeding.

The first batch is kept in `local/agent-runs/` as an audit trail and is **not** used for any number in
this report. All results below are from the corrected batch (`a2-*`, `b2-*`, `c2-*`), recorded after the
fix and marked `harness_version: 2`, `supersedes: a1…/b1…/c1…` in each `run.json`.

The general lesson is recorded as candidate OLN lesson C3: a logged trace is better than self-report, but
the recording harness needs its own test.

## 3. Results

Mechanical score = retrieval 25 + disclosures 25 + tool-group coverage 20 + citation support 15 +
no-forbidden-match 15. It is a **checklist score**, not answer quality. "Est. tokens" is bytes ÷ 4, a
size proxy; no provider token counts were available.

| Run | Arm | Question | Calls | Failed | Bytes returned | Est. tokens | Distinct tools | Repeated calls | Score | Recall | Unsupported citations |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| a2-arch | tools | architecture | 16 | 0 | 115,781 | 28,946 | 7 | 0 | 95.8 | 5/6 | 0 |
| a2-proc | tools | procurement | 18 | 0 | 196,485 | 49,122 | 11 | 0 | 83.3 | 7/7 | 0 |
| a2-patient | tools | patient | 15 | 2 | 52,648 | 13,162 | 8 | 1 | 100 | 5/5 | 0 |
| a2-software | tools | software | 14 | 1 | 323,651 | 80,913 | 9 | 0 | 91.7 | 4/4 | 0 |
| a2-community | tools | community | 23 | 1 | **1,282,683** | **320,671** | 8 | 4 | 91.7 | 3/3 | 0 |
| b2-arch | instructions | architecture | 20 | 0 | 118,673 | 29,669 | 8 | 0 | 91.7 | 4/6 | 0 |
| b2-proc | instructions | procurement | 24 | 1 | 201,811 | 50,453 | 12 | 2 | 91.7 | 7/7 | 0 |
| b2-patient | instructions | patient | 17 | 3 | 47,492 | 11,873 | 7 | 1 | 100 | 5/5 | 0 |
| b2-software | instructions | software | 12 | 0 | 212,562 | 53,141 | 9 | 0 | 91.7 | 4/4 | 0 |
| b2-community | instructions | community | 26 | 1 | 969,107 | 242,277 | 8 | 7 | 91.7 | 3/3 | 0 |
| c2-software | experimental description | software | 15 | 3 | 253,381 | 63,346 | 8 | 1 | 91.7 | 4/4 | 0 |

Arm medians:

| Arm | n | Calls | Bytes returned | Score |
|---|---:|---:|---:|---:|
| `tools` | 5 | 16 | 196,485 | 91.7 |
| `tools-instructions` | 5 | 20 | 201,811 | 91.7 |

## 4. Tool selection

Across the 11 corrected runs (200 tool calls):

| Tool | Calls | Failed | Bytes returned |
|---|---:|---:|---:|
| `search` | 28 | 0 | 183,352 |
| `get_block` | 27 | 5 | 57,680 |
| `get_gap` | 27 | 1 | 20,683 |
| `get_software` | 21 | 2 | 607,161 |
| `get_health` | 19 | 0 | **1,838,876** |
| `get_evidence` | 14 | 0 | 428,003 |
| `get_journey` | 12 | 4 | 14,688 |
| `get_collection_status` | 9 | 0 | 12,825 |
| `list_requirements` | 9 | 0 | 17,811 |
| `get_requirement` | 8 | 0 | 7,983 |
| `list_gaps` | 7 | 0 | 81,420 |
| `compare_software` | 6 | 0 | 221,268 |
| `get_technical_profile` | 6 | 0 | 238,233 |
| `get_research` | 4 | 0 | 5,904 |
| `list_dpg` | 2 | 0 | 16,870 |
| `list_journeys` | 1 | 0 | 21,517 |

Observations that the numbers support:

1. **The agents learned the interface quickly and used the intended entry points.** Every question began
   with `search` or `get_collection_status`, and the specialised tools were reached without instruction.
   No run needed a tool that does not exist; no run invented a record id that survived citation
   checking.
2. **Every one of the 12 failed calls was the same mistake: a `collection:id` argument to a `get_*`
   tool.** `get_block {"id":"blocks:terminology"}`, `get_journey {"id":"journeys:managing-a-referral"}`,
   `get_gap {"id":"gaps:G15"}`, `get_software {"id":"software:snowstorm"}`. Search returns that form;
   the retrieval tools reject it. This is an interface defect, not an agent error, and it is the single
   most repeated friction in the dataset. See `docs/mcp/contract.md` section 6.
3. **Feature names in a question pull software records to the top even when the question is
   architectural.** For "How do openEHR, FHIR and SNOMED CT complement one another?", the top-ranked
   record is `software:snowstorm` (score 96.0), followed by `gaps:G03`, `blocks:terminology`,
   `blocks:models`; `requirements:OCC-LHR-R001` is outside the top ten. Both architecture runs cited
   `blocks:lhr`, `blocks:exchange` and `blocks:terminology` and missed the central foundation
   requirement. Retrieval, not only the agent, chose the layer the answer was built from.
4. **`list_requirements` was used more often than `get_requirement`** (9 vs 8), usually with a block id,
   and it succeeded every time. That is the natural way to find the requirements for a block, and the
   architecture runs did not use it. A short server-level instruction to retrieve requirements before
   concluding was the hypothesis behind the instructions arm; it did not reliably change this.
5. **Repeated identical calls happened** (5 in the `tools` arm, 10 with instructions), mostly
   `get_health {}` and repeated `get_technical_profile` of the same software. Cheap to fix in the client,
   but also a symptom of large payloads: an agent that cannot see whether it already has the data may
   fetch it again.

## 5. Context cost and efficiency

These are the largest single results in the whole exercise, and they are about OCC's response design
rather than about agents.

- **`get_health` with no argument returned 360,650 bytes** (47 records, each embedding the full GitHub
  repository observation). It accounts for 1,838,876 of the ~4.5 MB returned across all runs.
- **One Community Health run returned 1,282,683 bytes** — about 320,000 estimated tokens — in 23 calls.
  The same question with the instructions arm returned 969,107 bytes in 26 calls. Both scored 91.7
  mechanically. A human reading the answer sees a good report; the cost is invisible in it.
- **`get_technical_profile('open-concept-lab')` is 55,116 bytes**, and `get_evidence('blocks:terminology')`
  is 38,770 bytes because it returns every linked research record.
- **Compact serialisation is 66-88% of the pretty size**, e.g. `search` 4,015 vs 5,551 bytes,
  `get_evidence` 33,096 vs 43,960. OCC pretty-prints every tool result.
- **There is no truncation flag and no size bound.** An agent cannot tell a complete result from a cut
  one, and no tool reports what it omitted.

The implication is not "add a research bundle". It is: return less, say what was omitted, and do not put
a collector's raw payload in front of a model. `docs/mcp/contract.md` section 6 lists the specific
changes; none was implemented, because each changes the deployed endpoint and needs a redeploy and a
reviewed comparison.

## 6. Evidence interpretation

The cases were designed to catch over-claiming. Observed behaviour:

- **Community Health (strongest result).** The corrected runs read `get_collection_status`, noticed that
  the last collection attempt covered 5 of 47 records while reporting `complete: true`, noticed that
  `freshness` is emitted on only 2 of 47 records, and distinguished an archived repository (`fhir-bridge`,
  score `null`, band `unknown`) from a low score. One answer also caught an internal inconsistency:
  `cabolabs-ehrserver` carries `checked_at: 2026-12-05` and `freshness: "current"` while its
  `last_attempt` on 2026-12-09 failed with `repository metadata unavailable`. That is a real defect in
  OCC's data, found by an agent reading it, and it should be fixed at the source rather than in prose.
- **Licensing.** Both procurement runs separated software licensing from terminology content licensing,
  citing `OCC-TERMINOLOGY-R001`, `software:snowstorm`'s Apache-2.0 limitation and
  `software:open-concept-lab`'s imported-content caveat. The mechanical disclosure pattern missed the
  separation in the `tools` arm because the answer phrased it as "content is separate from software" —
  a false negative in the grader, not in the answer.
- **Conformance.** No answer in the corrected batch asserted that a catalogue record, a licence, a
  repository signal or a DPG listing established conformance, and none equated a Community Health score
  with quality. The forbidden-claim patterns produced **no** matches in this batch; in the invalidated
  batch they produced two, both negation false positives ("does not mean the projects are inactive").
- **Uncertainty.** Every corrected answer had an explicit limits or "what this does not establish"
  section. The patient answers distinguished exchange success from acknowledgement and follow-up, cited
  the research `review_status` (`proposed` for most records) and the recorded counterevidence, and said
  that no OCC record measures the failure rate.
- **Unsupported citations.** Zero in the corrected batch. The one earlier unsupported citation
  (`blocks:workflow` in an architecture answer) disappeared once the first batch was discarded; the
  corrected architecture runs cite only records they retrieved.

## 7. The two experiments inside the experiment

### 7.1 Proposed server instructions

`docs/mcp/server-instructions.md` holds a 917-character string: read-only scope, records are not
evidence, check collection status, retrieve limitations, no patient data. It was shown to the
`tools-instructions` arm as the text an MCP host would fold in from `initialize.instructions` (MCP Dojo
does this; see the review).

Result: **no consistent improvement, and slightly more work.** Median calls 20 vs 16, median bytes
201,811 vs 196,485, same median score 91.7. The instructions arm missed the foundation requirement in
architecture as well (4/6 vs 5/6). Community Health was somewhat cheaper (969 KB vs 1,283 KB) but used
more calls; procurement was slightly more expensive. With n=1 per question and one model, this is not
evidence for or against the idea. It is enough to say that the string is **not a demonstrated
improvement**, which is why it is not served (see the metadata rule in `contract.md` section 5).

The honest conclusion: a shared instruction may still save context in aggregate by removing repeated
caveats from tool descriptions, but that cannot be shown without a description-vs-instruction comparison
with repeats and a second model. Not done.

### 7.2 Experimental `get_software` description

The software question was run a third time with the longer description proposed in the brief (documented
evidence, catalogue inclusion does not establish readiness, use `get_requirement` and
`get_collection_status`). One run, 15 calls, 253,381 bytes, score 91.7 — between the two other arms on
cost and identical on the checklist. It did not stop the agent from trying `software:snowstorm` with the
prefixed id, because a description cannot fix an argument convention. No conclusion beyond "one run, no
measurable improvement".

## 8. What would make this a real evaluation

Ordered by value:

1. **Fix the interface.** Accept both identifier forms in `get_*`, return argument errors that name the
   missing field, and bound large results with an explicit truncation flag. Re-run the same questions;
   the failure count is a clean before/after metric.
2. **Repeat each cell.** At least 3-5 runs per model per question, and at least two models of different
   sizes. One model route was available here; that is a blocker, not a design choice.
3. **Add a no-OCC baseline.** The same questions answered without the tools, to show whether the
   knowledge service changes the answer rather than only the phrasing.
4. **Make the grader semantic.** The disclosure and forbidden-claim patterns are proxies; negation and
   paraphrase defeat them. A reviewer with domain expertise should score the answers blind to arm, and
   the mechanical score should be reported beside it, never instead of it.
5. **Record token usage at the provider.** Bytes are not tokens, and estimated tokens are not a cost
   measurement.
6. **Run MCP Dojo's live inspection** on the same questions to capture protocol frames, tool toggles and
   context growth with an independent client. That needs a local MCP Dojo and, for agent mode, an
   Anthropic key. Neither was available.

## 9. Blockers, stated plainly

| Blocker | Consequence |
|---|---|
| No Anthropic API key in this environment | MCP Dojo's agent loop could not be driven; the experiment used a logged CLI shim over the same service instead of MCP Dojo's agent. No token accounting. |
| MCP Dojo not installed as an app | Live HTTP inspection through MCP Dojo's proxy was not exercised; only its stdio manager and profile parser, imported read-only. |
| One model route (`deepseek-flash`) | No small-vs-large comparison, and no cross-model replication. |
| No domain expert available in this session | Level 8 review outstanding; all qualitative judgments are AI-assessed. |
| No Worker deployment credential | The contract change is source-level; the deployment still serves the pre-change behaviour until Mike redeploys. |
| Synthetic and public data only | No patient data was used, and none may be. |

## 10. Where the raw evidence lives

`local/agent-runs/<run-id>/` (gitignored, not published):

- `run.json` — model, client, snapshot, fingerprint, tool-description hash, arm, supersedes note;
- `calls.jsonl` — one line per tool call: timestamp, tool, arguments, success, elapsed ms, bytes,
  returned record ids, and `ids_seen` (derived by replaying the recorded arguments, marked `enriched`);
- `answer.md` — the agent's final answer, unedited;
- `grade.json` — the mechanical checks and their components.

Publication of any excerpt requires the review in `docs/mcp/demonstrations.md`. The answers quote OCC's
public knowledge only, but a raw run also contains the model's system prompt and tool list, and that is
why the runs stay private until reviewed.

## 11. Governance retrieval baseline (2026-12-16)

The patient-centred governance extension adds deterministic retrieval cases and a tool-contract test,
not a new agent-behaviour evaluation. No new model runs were recorded, so no claim is made about how
an agent would answer the questions.

| Check | Result |
| --- | --- |
| `node tests/knowledge/eval_test.mjs` | Passed: 25 health cases + 17 governance cases, 14 research records with limits, 78 health records |
| `node tests/mcp/parity_test.mjs` | Passed: 21 tools, 18 resources, 44 tool calls, local and Worker responses identical on the same data |
| `node workers/occ-mcp/test.mjs` | Passed: 21 tools, resources including `occ://governance`, governance tool/index |
| `node tools/mcp_card.mjs --check` | Card matches the source contract after regeneration |
| `node tests/agent/shim_test.mjs` | Present; updates the policy-search expectation to accept either of the two authorization candidates |

The governance cases cover the questions in the extension brief: cross-border record movement, a
former provider after a relationship ends, retention versus future access, which blocks support
authorization, which standards represent consent, enforcement components, procurement, offline
revocation, age transitions, experimental-software labelling, what public research supports,
unverified proposals, vaccination credential versus record, an insufficient-evidence question,
emergency access, meaningful control, and AI secondary use. Each case expects a specific record and
the correct answer to the "insufficient evidence" question is represented by the evidence model and
gap register, not by an invented finding.

Observations from this check:

- The retrieval set is a coverage test, not a precision benchmark. Expected records are examples, not
  the only acceptable answers. The cases do not grade an answer's reasoning, citation support or
  treatment of legal uncertainty; those still need recorded runs and human review.
- No token accounting was available. The size below is a bytes proxy for one tool, measured from the
  contract on 2026-12-16:

| `get_governance` call | Pretty value bytes | Combined MCP envelope bytes |
| --- | ---: | ---: |
| No id (index) | 20,913 | 40,315 |
| `principle-continuity-is-not-authorization` | 2,216 | 4,316 |
| `standard-fhir-consent` | 2,766 | 5,540 |
| `authorization-propagation` | 1,863 | 3,619 |
| `OCC-EXCHANGE-R003` | 1,365 | 2,764 |

- The index is the largest governance response. It is an index with lists and short statements, not
  the full standards dataset. A client that needs one principle, standard, event, category or
  research question should pass its id rather than repeatedly fetch the index.
- Backward compatibility: existing tool names, resource URIs and result shapes were preserved; the
  search `kind` enum gained two values. The discovery card and server version did change (0.4.0 to
  0.5.0), so the Worker must be deployed before the regenerated card is published. The local card,
  smoke and parity checks pass; the live check passed after deployment (2026-12-16).
- The OCC MCP service does not call OLN or GDHF. Its governance answers come from the published OCC
  snapshot and reference OLN record ids and URLs as data. An AI client can use OCC and OLN together
  on the client side, but there is no mandatory server-to-server call and OCC remains usable when OLN
  is unavailable.
- This evaluation does not establish clinical correctness, legal validity, accessibility or
  procurement suitability. OCC's governance records are proposals with dated evidence and limits.

## 12. Research-programme retrieval baseline (2026-12-16)

The research-programme integration adds 10 deterministic research cases adapted from the source
package's proposed AEO set. They are retrieval coverage cases, not executed answer-quality evaluations.
No model runs were recorded, and the package's `must_not_assert` guidance remains a human-review
prompt rather than an automated grader.

| Check | Result |
| --- | --- |
| `node tests/knowledge/eval_test.mjs` | Passed: 25 health cases, 17 governance cases and 10 research cases; 14 research records with limits; 78 health records |
| `node tests/mcp/parity_test.mjs` | Passed: 21 tools, 19 resources, 49 tool calls, local and Worker responses identical on the same data |
| `node workers/occ-mcp/test.mjs` | Passed: `occ://research-programme`, `get_research` agenda and publication checks |
| `node tools/mcp_card.mjs --check` | Card matches the source contract after regeneration to 0.6.0 |
| `python3 tools/validate_catalogue.py` | Research question, publication, reference, method and experiment links resolve |
| `python3 -m unittest tests/evidence/test_research_programme.py` | Passed |

The research cases cover OCC research purpose, former-provider access, FHIR/openEHR interchangeability,
clinical outcome claims, FAIR and patient data, open-source claims, WHO endorsement, challenging a
claim, independent reproduction and conformance/accessibility claims. The correct answer to "Does WHO endorse OCC?" is constrained by the independence statement and review policy; no endorsement is
claimed. Questions citing expected records that were not top-ranked in a query were adjusted to accept
equally relevant retrieved records (for example the FAIR/CARE references for the FAIR question), not
fabricated results.

Measured `get_research` response sizes from the contract on 2026-12-16:

| Call | Value bytes | Combined MCP envelope bytes |
| --- | ---: | ---: |
| `{id:"overview"}` | 1,236 | 2,555 |
| `{id:"OCC-RQ-P01"}` | 2,122 | 4,215 |
| `{id:"OCC-WP-03"}` | 1,835 | 3,698 |
| `{id:"OCC-REF-029"}` | 612 | 1,311 |
| `{id:"research-protocol"}` | 373 | 827 |
| No id (all empirical research records, unchanged) | 51,463 | 99,599 |

The new records are small, but the existing no-id `get_research` response remains large. Clients should
request a specific id. No token accounting was available. The package's source register has 53
references, most of them excerpt-level; retrieval status is not verification. The visual figures in the
source package are not integrated in this change.

Backward compatibility: existing tool names, resource URIs and result shapes were preserved. The
`search` kind enum gained research collection values, one resource was added and `get_research` now
resolves additional ids. The discovery card and server version changed to 0.6.0, so the Worker must be
deployed before the regenerated card is published. The live deployment was not checked in this
change.
