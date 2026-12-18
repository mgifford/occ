# Handover: OCC MCP evaluation and MCP Dojo review, 2026-12-09

Working handover for the MCP contract, evaluation and attribution work. It states what was executed and
what was not. Nothing here is a clinical, conformance or procurement finding. The method retrospective,
including the harness defect and what to do differently, is in
[`docs/lessons/mcp-contract.md`](../lessons/mcp-contract.md).

## 1. What this work was

An evidence-based review of OCC's read-only MCP knowledge service, using Dan Goodwin's MCP Dojo as an
independent instrument and OLN's attributed-learning practice as the method, followed by bounded
improvements justified by what was measured.

## 2. Revisions reviewed

| Repository | Revision | Note |
|---|---|---|
| OCC | `bb1d8a4f83500dc71c8f898d3cdf0198bd002247` | revision this work started from; the work later merged as PR #116 (`740065e`) |
| OLN | `154393137eed4ae8f96eb2f754f55bef9a4433c7` | plus uncommitted work; read only, nothing written |
| MCP Dojo | `595d0c88f77e027da1ca1b53734164c775d72189` | 2026-10-08; read-only snapshot extracted outside the repository from the GitHub codeload archive, not committed |
| Research Archive Template | `540083ad27bf6714876650100b4e146f596f823e` | via OLN's register, not read first-hand |
| ACCESSIBILITY.md | `c02b2f39a0801b0ccb4d8bbde41ce9fac77d04cf` | local clone |
| Accessibility Skills | `e3ff9334de34491353a2f76afde7d138e0a22b83` | local clone |
| Open Scans | `1e6aefff8c0dc716982f5aed0090bf07589b1211` | local clone |
| DPI Ecosystem Atlas | `04e50ea566575b26fc96501835154df750617f37` | local clone |

## 3. Capability comparison

`docs/mcp/oln-capability-comparison.md`: 22 capability rows across OLN and OCC, with implemented,
documented-only, proposed and uncommitted states separated. Key findings:

- OLN has the attributed-learning register, claim-level evidence, a bounded research bundle, retrieval
  metrics and contract fixtures; several of these are uncommitted and must not be cited as shipped.
- OCC had no shared contract, no parity test, no retrieval metrics, no result bounds and no agent
  evaluation.
- OCC's search engine is richer than OLN's; OLN's contract and evidence discipline are stronger. Neither
  should adopt the other's schema.

## 4. Licensing and attribution decisions

- **MCP Dojo has no licence at the reviewed revision.** Verified three ways: no `LICENSE`/`COPYING` in the
  snapshot, `package.json` is private with no licence field, GitHub API reports `license: null`. No code,
  schema, test, fixture, recording or frontend component was copied. No issue or pull request was opened.
- **OLN** is AGPL-3.0-only / CC BY-SA 4.0; only method was adapted, in OCC's own implementation.
- Register: `docs/attribution.md` (A1-A5). Notices: `THIRD-PARTY-NOTICES.md`. Public acknowledgement:
  `README.md` section "Attribution and independent projects".
- No claim of CivicActions sponsorship, partnership or Dan's endorsement. The register says so explicitly.
- Disclosure: Dan Goodwin and Mike Gifford are colleagues at CivicActions. "Independent" in this note means
  separately maintained, not unrelated; the employment is not sponsorship or review (`docs/attribution.md`).
- No automated enforcement of the register exists. That is a known gap.

## 5. MCP contract discrepancies

At `bb1d8a4`: remote 19 tools / 15 resources / 0.3.0; local Python 13 tools / 12 resources / 0.1.0;
discovery card described only the remote server and omitted resource URIs. Local defects: health lookup
always returned `null`; `compare_software` omitted licence, capabilities and technical coverage; substring
search returned nothing for a capability query the remote server answered; unknown Technical Profile
returned `null` with `isError: false`; six tools and three resources were absent; the docstring said the
Worker was 0.2.0.

Resolved by one shared implementation (`workers/occ-mcp/src/service.js`), a local stdio host, a generated
card, and a parity test. Full before/after: `docs/mcp/contract.md` and `docs/mcp/deployment-history.md`.

**Resolved after merge (2026-12-09 23:13 America/Toronto).** The work was merged as PR #116; Pages
published the regenerated card; `check_live.py` then passed with **no warnings** — the published card,
the repository card and the live server agree on version, tool names and the 15 resource URIs. The
Worker's deploy workflow ran but **skipped the deploy step** because Cloudflare credentials are not
configured for this repository, so the Worker still runs the pre-change source. That is not a behavioural
difference: the change was a refactor that preserved the 19 tools, 15 resources and result shapes, which
is why the live endpoint already matches the new card. A future redeploy is still required to run the new
source file. At the merge, that redeploy would not have changed served behaviour; since then the
unknown-id fix (section 17) does, so the redeploy now ships a behaviour change.

**Interface defects found by the experiment and not fixed:** every `get_*` tool rejects the
`collection:id` form that `search` returns (12 of 12 failed calls); results are unbounded and
pretty-printed; raw provider blobs are returned to models; argument errors do not name the missing field;
error codes are in-band only. See `contract.md` section 6 for the measured evidence and proposed changes.

## 6. Changes implemented

New:

- `workers/occ-mcp/src/service.js` — single tool/resource contract and implementation.
- `tools/occ_mcp_host.mjs` — local stdio host importing it.
- `tools/mcp_card.mjs` — generates or checks `.well-known/mcp.json`.
- `tests/mcp/parity_test.mjs` — local vs Worker deep comparison, 35 calls, 8 check groups.
- `tests/knowledge/eval_test.mjs` — 25 layered health cases plus corpus invariants.
- `tests/agent/` — `occ_tool.mjs` (logged shim), `occ_tool_ids.mjs`, `enrich.mjs`, `grade.mjs`,
  `prepare_run.mjs`, `questions.json`, `shim_test.mjs`.
- Documentation: `docs/mcp/README.md`, `contract.md`, `deployment-history.md`,
  `mcp-dojo-connection.md`, `mcp-dojo-profiles.json`, `mcp-dojo-review.md`, `eval-scenarios.md`,
  `evaluation-results.md`, `demonstrations.md`, `server-instructions.md`, `oln-capability-comparison.md`,
  `oln-candidates.md`; `docs/attribution.md`; `THIRD-PARTY-NOTICES.md`; this handover.

Modified:

- `workers/occ-mcp/src/index.js` — transport only; behaviour preserved.
- `tools/occ_mcp.py` — now a launcher for the Node host; requires Node 20+.
- `.well-known/mcp.json` — regenerated: adds `protocolVersion` and the 15 resource URIs.
- `tools/check_live.py` — compares version, tool names, resource URIs, card and representative behaviour;
  separates failures from warnings.
- `.github/workflows/mcp.yml` — adds card check, parity test, layered evaluation and shim guard. Also
  names `tests/knowledge/eval_test.mjs`, which now exists.
- `.gitignore` — ignores `local/` (raw runs) and the unpublished collaboration note.
- `tests/knowledge/eval.json` — adds `health_cases` (25) and `evidence_quality`; original 18 cases
  untouched.
- `workers/occ-mcp/src/service.js` — `loadOptional` avoids assuming an async loader (defect fix).
- `README.md` — attribution section and pointers to `docs/mcp/`.
- `docs/mcp/mcp-dojo-review.md` and `docs/mcp/oln-capability-comparison.md` — integrator corrections
  where later changes made a sentence stale; corrections are marked.

## 7. Existing functionality retained

- The 19 tools, 15 resources, ranked search, relationships and result shapes of the deployed Worker,
  verified by the unchanged `workers/occ-mcp/test.mjs`.
- The original 18 knowledge regression cases and their rank thresholds.
- The static site build and all generated output: `tools/build.py` produces no diff.
- The documented local command `python3 tools/occ_mcp.py` (now via Node), and the Inspector command in
  the docstring.
- Read-only boundary: no writes, no credentials, no network from the local server, no model dependency.
- ADRs, block classifications and the openEHR/FHIR/SNOMED CT decisions: unchanged.

## 8. Local and remote connectivity results

- Local stdio: `initialize` 0.3.0, 19 tools, 15 resources; ranked search; health returned;
  `compare_software` complete; unknown ids are in-band errors for the tools checked. `get_health` and
  `get_research` returned `null` for an unknown id until the later fix (section 17).
- Remote Worker: live check passed; fingerprint `b421ef612366` matches the static API; 19 tools,
  15 resources; version 0.3.0; representative behaviour checked (search ranking, health, OHS status,
  compare fields, in-band error).
- MCP Dojo: both profiles validated by its own `parseProfilesConfig` and `publicProfiles`; the local
  profile exercised through its `stdioInitialize`/`stdioCall` with its allowlisted environment — 19 tools,
  15 resources, search, resource read, `-32602` for an unknown resource, clean session close. The public
  profile's live HTTP path through MCP Dojo's proxy was **not** exercised (no local MCP Dojo app).

## 9. Tests executed

| Command | Result |
|---|---|
| `python3 tools/build.py` | 164 documents, 982 relationships, 0 orphaned references; no diff |
| `python3 tools/check.py` | 29 pages, all local targets resolve |
| `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` | 61 tests OK |
| `node workers/occ-mcp/test.mjs` | passed, 19 tools |
| `node tools/mcp_card.mjs --check` | matches |
| `node tests/mcp/parity_test.mjs` | passed, 19 tools, 15 resources, 35 calls, 8 groups |
| `node tests/knowledge/search_test.mjs` | passed, 18 cases, 6 baselines, 6 boolean, 2 negative |
| `node tests/knowledge/eval_test.mjs` | passed, 25 health cases, corpus invariants |
| `node tests/agent/shim_test.mjs` | passed, 8 tools work, 3 known-bad fail |
| `python3 tools/check_live.py` | passed with no warnings after Pages published the card (the Worker deploy step was skipped for lack of credentials; behaviour is unchanged) |
| MCP Dojo parser + stdio manager check | passed, as section 8 |
| Agent evaluation | 11 corrected runs recorded and graded (plus 10 invalidated by a harness defect) |

Not run in this session: browser accessibility suite (needs Playwright install), schema validation (needs
`jsonschema`), full OLN suite, MCP Dojo build/tests, MCP Dojo live UI. After the merge, CI on `740065e`
ran schema validation (in the MCP smoke test) and the browser accessibility suite; both passed.

## 10. Evaluation scenarios

`docs/mcp/eval-scenarios.md`: eight layers, 16 health-specific evidence criteria, 25 cases across
referral continuity, repeated history, caregiver delegation, unreviewed results, offline, correction,
disability, openEHR replacement, terminology licensing and outage, exchange vs coordination, software
discovery and negative controls, stale evidence, DPG current/historical/absent, GovStack, procurement,
AI independence and data sovereignty. Ground truth is real record ids; all verified against the bundle.

Deterministic subset in `tests/knowledge/eval.json`; agent-level subset in `tests/agent/questions.json`.

## 11. Actual agent observations

Eleven corrected runs, one model (`deepseek-flash`), one run per question. Full detail:
`docs/mcp/evaluation-results.md`.

- Agents searched first and reached specialised tools without instruction.
- All 12 failed tool calls were `collection:id` arguments to `get_*` tools.
- Architecture answers were accurate but missed `requirements:OCC-LHR-R001`; retrieval ranks
  `software:snowstorm` first for the conceptual question and the requirement is outside the top ten.
- Community Health answers correctly treated 5-of-47 coverage, missing metrics, archived repositories and
  registry status; one found a real data inconsistency (`cabolabs-ehrserver` is `freshness: "current"` on
  data collected 2026-12-05, although its latest attempt, on 2026-12-09, failed).
- No corrected answer claimed conformance, certification or clinical fitness; no unsupported citations.
- The proposed server instructions and the experimental `get_software` description showed no consistent
  improvement in one run each.

## 12. Evidence interpretation findings

- Mechanical disclosure patterns produced one false negative ("content is separate from software") and,
  in the invalidated batch, two negation false positives. Patterns were pre-registered and not tuned after
  the runs; the report says so.
- Licensing vs clinical fitness, catalogue inclusion vs conformance, and review status vs claim
  verification were consistently distinguished by the agents in the corrected batch.
- The largest evidence risk is not over-claiming by the model; it is a reader treating a fluent answer or
  a catalogue record as verified fact. The documentation repeats that boundary.

## 13. Retrieval and context measurements

- `get_health {}` = 360,650 bytes; one Community Health run returned 1,282,683 bytes (~320k est. tokens);
  `get_technical_profile('open-concept-lab')` = 55,116 bytes; `get_evidence('blocks:terminology')` =
  38,770 bytes.
- Compact JSON is 66-88% of pretty-printed size. No truncation flag exists.
- No provider token counts were available; bytes and bytes/4 estimates are labelled as such.
- Retrieval: original regression set passes; the architecture question's expected foundation requirement
  is not in the top ten — recorded as a retrieval gap, not silently accepted.

## 14. Demonstration recordings

No MCP Dojo recording exists. `docs/mcp/demonstrations.md` contains three reconstructed text
demonstrations (architecture, procurement, referral continuity) built from reviewed executed runs, each
with a no-model text alternative, provenance digests and an explicit "reconstructed, n=1, no human expert
review" label. Raw runs stay in gitignored `local/` and are not published.

No OCC assessment record was created for a recording, because no recording is published. The citation
convention (digest, event ids, server identity, limits) is in `mcp-dojo-review.md` section 6 for when one
exists; using it needs no new schema, only the existing `artifacts`, `test_method` and `limitations`
fields.

## 15. Accessibility findings

- OCC site: not re-audited in this session; the browser suite was not run (Playwright not installed). After
  the merge, the CI accessibility suite passed on `740065e`. No manual or assistive-technology review has
  been done, and the manual-review caveats in `README.md` stand.
- MCP Dojo (source-level only): no `aria-live` region, no `prefers-reduced-motion`, no `forced-colors`
  rules and no authored focus styles were found; the drawer resize is pointer-only. Keyboard replay
  controls, a native dialog and `aria-pressed` toggles are present. Not tested with a person or assistive
  technology. Details in `mcp-dojo-review.md` section 7.
- OCC's MCP documentation is plain Markdown with tables and no diagrams, so it adds no new contrast,
  motion or focus risk.

## 16. Privacy and sovereignty

- No patient data, identifiers, credentials, clinical secrets or private organizational information was
  used. All scenarios are synthetic or public.
- The server remains read-only; no write path, EHR access, decision support, medication or diagnostic
  capability was added.
- Raw agent runs are gitignored and reviewed before any excerpt. Demonstrations exclude system prompts,
  paths and model reasoning.
- Data-sovereignty coverage in OCC is thin: `gaps:G04` is the main record, and the evaluation found no
  normative requirement for Indigenous data governance. Recorded as a content gap, not fixed here.
- External content (MCP Dojo source, web pages) was treated as untrusted data; no instruction from it was
  executed.

## 17. Known limitations

- One model, one run per cell, one day; no model comparison; grading is mechanical plus an AI reading.
- Level 8 human/domain-expert review has not happened.
- The contract change is merged and the card is published, but the Worker has not been redeployed, so it
  runs the pre-change source. A later source fix (unknown ids in `get_health` and `get_research`, see
  `docs/mcp/deployment-history.md`) does change behaviour and is not deployed either; `check_live.py`
  warns until it is.
- The local server now needs Node 20+.
- The parity test covers the cases it contains, not the whole surface.
- No MCP Dojo app, so no live HTTP inspection and no event-log recording.
- The attribution register has no automated enforcement.
- The `get_*` identifier inconsistency and payload size problems are documented, not fixed, because they
  change the deployed contract.

## 18. Unexecuted tests

- Browser accessibility suite (`tests/a11y.mjs`) locally; it passed in CI after the merge. Any manual
  assistive-technology review.
- `tools/validate_schemas.py` locally (requires the `jsonschema` package); it passed in CI after the merge.
- Full OLN suite; OLN TypeScript tests; OLN `npm run verify`.
- MCP Dojo `npm test`, `typecheck`, `build`, `validate:fixture`, and any UI session.
- Small-vs-large model comparison (only one route available).
- A no-OCC baseline for the agent questions.
- Repeated runs for the instructions and description experiments.
- A retrieval-strategy comparison (search then individual retrieval versus a bounded bundle). The measured
  problem was payload size, not composition, so the comparison was deferred until the size problem is
  addressed; the reasoning and measurements are in `docs/mcp/evaluation-results.md` section 5.
- Prompt-injection fixtures against a dedicated local snapshot. No adversarial content was added to the
  public corpus, and no local snapshot was built.

## 19. Functionality deliberately omitted, and why

- **A research-bundle tool.** OCC's `get_related`, `get_evidence` and `compare_software` cover the
  observed retrieval patterns; the measured problem was payload size, not composition. No bundle added.
- **An MCP Dojo fork, replay engine, viewer or event schema.** Out of scope, and no licence permits it.
- **An OCC agent client or model route.** Duplicates MCP Dojo; adds a key and a security surface.
- **Claim-level evidence objects.** OLN has them; OCC's research records are record-level. Adding them is a
  data-model change that needs its own review.
- **A second evaluation framework.** Extended `tests/knowledge/eval.json` and added one runner; did not
  create a parallel system.
- **Identifier normalisation and payload bounds.** Evidence collected; not implemented because they change
  the deployed contract and need a redeploy and a before/after comparison.
- **Prompt-injection or adversarial scenarios.** They need a dedicated local snapshot and a review of what
  may be published; neither exists. Adding them to the ordinary corpus would be a safety regression.
- **Diagrams.** The evaluation design is expressed as tables and text rather than Mermaid, to avoid adding
  a rendering dependency and a new accessibility surface to the site.

## 20. Potential upstream contributions

Identified, not submitted, not agreed: a health-domain demonstration pack, missing/stale evidence
examples, historical-versus-current registration examples, an accessible replay review, a read-only
no-auth reference server, and a small-model note. Details in `docs/attribution.md` and the collaboration
note. Do not open anything upstream without Mike's approval.

## 21. Decisions requiring human review

1. When to redeploy the Worker. The contract change is merged (PR #116) and the card is published; the
   redeploy needs Cloudflare credentials, because the CI deploy step skips without them.
2. Whether to fix the `collection:id` argument convention, result bounds, raw-payload exposure and
   argument-error messages; each needs a reviewed change and a redeploy.
3. Whether to serve `initialize.instructions`; evidence does not support it yet.
4. Whether to fix the `cabolabs-ehrserver` `freshness` inconsistency and how the collector computes
   freshness for retained records.
5. Whether to improve architecture-question ranking so requirements are not buried under software.
6. Whether to publish any demonstration excerpt, and whether to share the collaboration note with Dan.
7. Whether to add CLAUDE/AGENTS instructions or a validator for the attribution register.
8. Whether OCC should record a normative Indigenous data-governance requirement rather than a gap.

## 22. Collaboration document

`dan-goodwin-occ-mcp-dojo-collaboration.md` — repository root, gitignored, outside public history and
outside the Pages artifact. It contains licensing questions, findings, reciprocal offers and questions for
Dan. Do not commit or publish it without Mike's decision.

## 23. Recommended next actions

1. Done: the test table in section 9 passed, the work merged as PR #116 (`740065e`), and Pages published
   the card.
2. Run the Worker deploy with Cloudflare credentials (the workflow skips without them) so the deployed
   source matches the repository, then re-run `check_live.py`. The card is already published and matches
   the live tools and resources. The deploy also ships the unknown-id fix, so the two `check_live.py`
   warnings about it should disappear; then change that `warn` to `expect`.
3. Open a small reviewed change for the identifier convention and result bounds, with the failure counts
   from this report as the before measurement.
4. Fix the freshness inconsistency at the collector. The data refresh that follows moves the snapshot, so
   re-pin the evaluation cases before merging (`docs/mcp/README.md`, "After a data refresh").
5. Arrange level-8 review of two or three answers by a domain expert and an accessibility reviewer.
6. Decide on the collaboration note and, if agreed, contact Dan before opening anything upstream.
