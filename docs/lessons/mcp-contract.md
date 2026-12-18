# Lessons learned: OCC's MCP contract and agent evaluation

Status: retrospective, 2026-12-09, from the work recorded in `docs/handover/2026-12-09-mcp-evaluation.md`.
It is about method and interfaces, not about digital health. The health-specific findings stay in
`evaluation-results.md`; the generalisable versions are drafted for OLN in `oln-candidates.md`.

## 1. Two implementations of "the same" server will disagree, and the version number will hide it

The published discovery card, the Worker and the local server all answered to `occ-knowledge`. Two of
them were compatible. The third served 13 tools instead of 19, substring search instead of the ranked
engine, a health field that was always `null`, and a comparison tool missing three of its fields. Every
artifact looked plausible on its own. The card was accurate about the deployment and silent about the
local server; the local docstring named a version one release behind its own code; the live check compared
counts and fingerprints and passed.

What actually fixed it was not a version bump. It was **one implementation and a test that runs both
transports against the same data and deep-compares 35 calls, including failures**. The count assertion was
the weakest part of the old check; the behavioural assertion is the part that would have caught the null
health field.

Lesson: if two entry points must behave the same, make them the same code. If they cannot be, compare
outputs, not identities.

## 2. Test the evaluation harness before you trust a single result

The first ten recorded runs are invalid. A synchronous loader in my evaluation shim met a service that
called `.catch()` on an optional load, so `get_software` and `compare_software` failed on every call of
every run. The other 17 tools worked, the answers looked good, and the grader scored them. Nothing in the
output said "two tools were missing" — the agents compensated with other tools and moved on.

The defect was found only when I called `get_software` directly while writing the report. The parity test
did not catch it because it tests the servers, not the shim.

Lesson: an evaluation harness is a system under test too. The fix was threefold — stop assuming the loader
is a promise, add `tests/agent/shim_test.mjs` that calls the shim exactly as an agent would, and disclose
the invalid batch instead of quietly re-running. The invalid runs are still on disk, labelled.

## 3. The identifier convention is part of the contract

Twelve of twelve failed tool calls in the corrected batch were the same mistake: passing `collection:id`
(what `search` returns) to a `get_*` tool that accepted only the bare key. One architecture run retried
the same failing argument eight times before adapting; one patient run tried the prefixed form twice
before listing journeys and using the bare key.

No amount of description engineering fixes this. A description cannot change an argument convention. An
agent learns the identifiers a tool returns, so every tool should accept them — normalise in one function,
keep the schemas honest, and test both forms.

Related and smaller: `get_software {}` returned "unknown software id" rather than "id is required", which
invites a retry loop. Error messages are interface.

## 4. Unbounded results make good answers expensive and invisible

`get_health` with no argument returned 360,650 bytes because every record embeds the full GitHub
repository observation. One Community Health run returned 1,282,683 bytes, about 320,000 estimated tokens,
in 23 calls. `get_technical_profile('open-concept-lab')` is 55,116 bytes. Pretty printing adds 12-34% on
top. No tool reported what it had omitted, and no result said whether it was complete.

The agents still produced good answers. That is the trap: the cost is invisible in the transcript and in
the score. Nobody reading the final report would know.

Lesson: bound the result, say what was cut, and do not put a collector's raw payload in front of a model.
Keep the provenance in the data, not in every response.

## 5. Discovery metadata must describe what is deployed, not what is intended

I drafted a short `initialize.instructions` string, added it to both transports, generated a card that
advertised it — and then reverted it, because the deployed Worker did not serve it. Advertising it would
have made the card describe a capability rather than an observation, which is the same failure class as
the 0.3.0 card describing a Worker while a 0.1.0 server shared the name.

The experiment on the string then found no consistent improvement (median 20 calls versus 16, same
median checklist score, one run per question), so there is no behavioural argument to rush it either.

Lesson: serve it, deploy it, verify it, then document it. In that order.

## 6. Mechanical claim checks are proxies, and negation defeats them

Pre-registered patterns for forbidden claims flagged two sentences that said the opposite of the forbidden
claim ("it does not mean the projects are inactive"; "whether a project is dead or abandoned"). A required
disclosure pattern missed a correct section titled "Licensing: content is separate from software" because
it expected a different phrasing.

The patterns were pre-registered and I did not tune them after seeing the answers, because a grader tuned
to its answers measures nothing. Instead the report shows both numbers and says which misses were grader
errors. The patient answer scoring 100 is a checklist result, not a quality judgment.

Lesson: automate presence, retrieval and citation support. Read claims. Say which is which.

## 7. Reproducibility needs dates, digests and a disposition for bad data

Every run has `run.json` with model, client, snapshot, fingerprint, tool-description hash and arm;
`calls.jsonl` with per-call arguments, bytes, duration and ids; `answer.md` unedited; and `grade.json` with
the mechanical checks. The demonstrations quote answer digests and call-log digests, and label themselves
reconstructed rather than recorded.

That is what made it possible to discover the shim defect, discard a batch without losing the audit trail,
and keep the published report honest about both.

Lesson: record enough that a later reader can disagree with you, and keep failed runs.

## 8. Licensing is a gate before design, not a footnote

MCP Dojo has no licence at the revision reviewed. That single fact decided the architecture of this work:
no code, no schema, no tests, no fixtures, no frontend; describe documented behaviour, write OCC's own
profile and own logs. Had I started by reading the code for reuse, I would have built a plan I could not
ship.

Lesson: check the licence at the revision before deciding what to borrow. Credit the idea, do not copy the
expression, and do not imply endorsement.

## 9. Generated artifacts need a staleness check at the top of the chain

`api/tools.json` is generated by the build from `.well-known/mcp.json`, which is generated from the service
contract. A stale card therefore surfaces indirectly as a stale API file — which works, but only by
accident. The CI workflows now include `.well-known/mcp.json` in the generated-file diff check, and the
MCP workflow runs `node tools/mcp_card.mjs --check` explicitly.

Lesson: when there is a chain of derived files, check the first link directly, not only its descendants.

## 10. What I would do differently

1. Write the shim self-test before the first model call, not after the first batch.
2. Fix the identifier convention before measuring tool selection; 12 wasted calls per 200 is a large
   fraction of the interface evidence.
3. Bound `get_health` and exclude raw provider blobs before the evaluation, so the context numbers measure
   the server rather than the payload accident.
4. Run two repeats per cell from the start; n=1 cannot separate an arm effect from model variance.
5. Skip the `get_software` description experiment until the argument convention is fixed, because the
   description cannot affect the failure it was meant to test.
6. Read fewer files more carefully in the first pass and write the capability comparison before touching
   code, as the brief asked. The comparison was better after the fact, but it would have been cheaper
   before.

## 11. What remains for whoever picks this up

Priorities, from the handover: deploy the Worker before publishing the new card; then fix the identifier
convention, payload bounds, raw-payload exposure and argument messages as one reviewed change with the
failure counts as the before measurement; fix the `cabolabs-ehrserver` freshness inconsistency at the
collector; arrange level-8 human review of two or three answers; decide whether to contact Dan.

The generalisable items are drafted for OLN in `oln-candidates.md`, unsubmitted. Nothing was opened
upstream.
