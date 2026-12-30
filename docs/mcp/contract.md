# OCC MCP contract: one implementation, two transports

Status: working note, 2026-12-16. Describes what the server does, what it did at the revision this
work started from, and what is still unproven. It is not a conformance document.

## 1. Why this exists

OCC had two MCP servers that disagreed:

| | Local, at `bb1d8a4` | Remote, at `bb1d8a4` |
|---|---|---|
| Entry point | `tools/occ_mcp.py` | `workers/occ-mcp/src/index.js` |
| Server version | `0.1.0` | `0.3.0` |
| Tools | 13 | 19 |
| Resources | 12 | 15 |
| Search | substring match on one field bundle, `limit` ≤ 25, no synonyms or phrases | shared ranked lexical engine with stemming, vocabulary concepts, acronyms, phrase boosts, Boolean syntax, `limit` ≤ 50 |
| `kind` values | `blocks`, `software`, `requirements`, `gaps`, `research` | adds `journeys` |
| `get_software.health` | always `null` — looked up `HEALTH` by `id`, but health records are keyed by `software_id` | returns the health record |
| `compare_software` | omitted `licence`, `capabilities` and Technical Profile coverage | returned all three |
| Unknown Technical Profile | returned `null` with `isError: false` | in-band error |
| Discovery card | described the remote server only | — |

The published discovery card (`.well-known/mcp.json`) described the tool and resource contract at version
`0.3.0`, matching the deployment and not the local server. So the documentation was accurate about the
deployment and silent about a local server that shared the name, version family and `occ://` scheme
while answering differently. That is the drift this work resolves.

The observations are reproducible from the revision:

```sh
git show bb1d8a4:.well-known/mcp.json | python3 -m json.tool | head -20
git show bb1d8a4:tools/occ_mcp.py | grep -c "'name':"
git show bb1d8a4:workers/occ-mcp/src/index.js | grep -c "name: '"
```

## 2. The single contract

`workers/occ-mcp/src/service.js` is now the only definition of:

- server identity (`occ-knowledge`, version `0.6.0`) and protocol version (`2025-06-18`);
- the 23 tools: names, titles, descriptions, read-only annotations, input schemas and the `search`
  output schema;
- the 20 `occ://` resources: URI, name, description, and the data path each reads;
- research provenance fields (`retrieval`, `verified_at`, `review_status`, `review_note`, `reviewed_by`
  and `assisted_by`) and the publication gate that withholds quantitative fields until a record is
  `reviewed`;

- result envelopes, including `structuredContent` for array results and in-band `isError` for tool
  failures;
- the ranked search and relationship logic, via `assets/knowledge-search.js`.

The migration extension adds `get_transition` and `occ://transitions` over
`data/transitions.json`. The patient-centred governance extension adds one consolidated
`get_governance` tool and one `occ://governance` resource over `data/governance.json`, plus the
`governance` and `governance-questions` search kinds. Governance principles, standards, lifecycle
events and research questions are also documents in the shared knowledge bundle. `get_governance`
returns proposed architectural interpretation and research context, not a consent standard, legal
advice or clinical validation. It does not require OLN or GDHF to be available. `get_transition` returns proposed transition guidance and never approves a
clinical transfer. Transition patterns and migration research questions are also documents in the
shared knowledge bundle, searchable with the `transitions` and `migration-questions` kind filters.

The WHO DPI-H alignment extension adds `get_who_dpi_h` and `occ://who-dpi-h` over
`api/who-dpi-h.json`, plus the `who-alignment` search kind. With no id it returns a bounded index;
with a stable id it returns one local goal, component, proposed Appendix C review entry or source.
It preserves dates, limitations and reviewer status. It is an interpretation of WHO/ITU DPI-H
Draft V1.0, not a WHO requirement or conformance claim.

The GovStack extension adds one narrow `get_govstack_mapping` lookup over the reviewed
`govstack_sources`, `govstack_mappings` and `govstack_procurement` fields in `data/catalogue.json`.
It returns source URL, edition, revision, module, mapping status, mapping evidence scope, affected
journeys and unresolved limitations. Lookups are by OCC requirement id, mapping id, source key, or
upstream requirement id/working label; unknown arguments and URL values are rejected, and a
missing match returns explicit `state: "unknown"`. `compare_source_key` compares two reviewed
source snapshots only. It never reads `data/govstack-monitor-baseline.json`, candidate snapshots,
the monitor workflow or an external URL. Both transports use this same projection, so the
stdio and Worker answers remain identical. The scoped denial for a vaccination-credential check is
returned explicitly: it is not authority to read the whole history and no product is qualified.

Two transports load it and nothing else:

- `workers/occ-mcp/src/index.js` — Streamable HTTP for Cloudflare Workers, plus `/health`, `/api/search`,
  `/api/summary`, `/api/knowledge` and `/api/related`. It supplies `load`/`loadPath` over `fetch` with a
  five-minute cache. It also applies [request limits](../../workers/occ-mcp/README.md#limits) that the
  local transport does not have.
- `tools/occ_mcp_host.mjs` — stdio for local use, reading the same generated JSON from disk.
  `tools/occ_mcp.py` is a launcher for it, so the documented command is unchanged.

Consequence: a tool cannot exist in one transport and not the other, and a result shape cannot differ
between them, without a test failing.

### Why Node is now required locally

The local server used to be an independent Python implementation. Keeping two implementations is what
produced the 13/19 split, the broken health lookup and the weaker search; the choices were to port the
missing behaviour into Python (two implementations, two chances to drift) or to share one
implementation (a runtime requirement). OCC already requires Node for its Worker tests and CI, so the
second is the smaller and more honest cost. `tools/occ_mcp.py` exits with a clear message if `node` is
not on `PATH`.

## 3. Derived representations

`.well-known/mcp.json` is generated from the contract:

```sh
node tools/mcp_card.mjs           # write
node tools/mcp_card.mjs --check   # fail when stale (CI)
```

The card now also lists the 20 resources and the protocol version, which the previous hand-written
card omitted while claiming `resources: true`.

## 4. Tests

`tests/mcp/parity_test.mjs` drives the real local process over stdio and the Worker in-process over the
same on-disk data, then deep-compares:

- `initialize`, `tools/list`, `resources/list`, all 20 `resources/read`;
- 53 tool calls including deliberate failures (unknown id, missing argument, wrong arity, unknown
  tool), and a check that every successful result's `structuredContent` is an object, as MCP
  requires;
- semantic guarantees that equality alone would miss: ranked search finds `software:open-policy-agent` or `software:openfga`
  for "policy-based authorization"; `get_software` returns the stored health record; `compare_software`
  reports licence, capabilities and technical coverage; an empty query returns zero results;
- the card against the served tools and resources;
- batch equivalence.

It passes: 23 tools, 20 resources, 65 calls, 8 check groups. `workers/occ-mcp/test.mjs` and
`tests/knowledge/search_test.mjs` still pass unchanged, and CI runs all three plus the card check and
the layered evaluation set.

## 5. Deployment honesty

`tools/check_live.py` now compares the deployment with the repository card: fingerprint and snapshot
against the static API, server identity and version, tool names, resource URIs, and behaviour that the
documentation relies on (health returned, OHS status returned, ranked search, `compare_software`
fields, in-band errors). It also fetches the published card and reports when Pages has not yet
published the current one.

A warning is not a pass. At the time of writing there are none: the work merged as PR #116, Pages
published the regenerated card, and the live check passed with no warnings — the published card, the
repository card and the live server agree on version, the 20 tools and the 17 resources. The Worker's
deploy step was skipped for lack of credentials, so it still runs the pre-change source; the refactor
preserved behaviour, so that is a source-level lag, not a capability gap. The dated record is in
[`deployment-history.md`](deployment-history.md).

One later source change does alter behaviour and is not deployed: `get_health` and `get_research` with
an unknown id now return an in-band error instead of `structuredContent: null`, which MCP SDK clients
reject. The card is unchanged, so it claims nothing new, and `check_live.py` warns until the Worker is
redeployed. See the 2026-12-09 "unknown ids" entry in [`deployment-history.md`](deployment-history.md).

Rule for any future change to the contract: **do not publish a capability the deployment does not
serve.** The card is generated from the contract, so a contract change that alters behaviour requires a
Worker deploy before the commit that publishes the new card. If that is not possible in one step, the
change waits. This is a rule about capability, not about file layout: a refactor that preserves every
response does not need to block on a deploy.

The 2026-12-16 patient-centred governance extension changes the contract to `0.5.0`, adds
`get_governance` and `occ://governance`, and regenerates `.well-known/mcp.json`. The Worker was
deployed before the merged card was published, and the live check passed after publication
(then 21 tools, 18 resources, matching snapshot and fingerprint).

The 2026-12-16 research-programme extension changes the contract to `0.6.0`, adds the
`occ://research-programme` resource and research search kinds, and extends `get_research` to resolve
proposed agenda questions, working-paper metadata, cited references, methods and the programme
overview. The 0.6.0 Worker was deployed and the live check passed after card publication (21 tools, 19
resources). For future releases, deploy the Worker before the card and run `python3 tools/check_live.py`
after both deployments.

This is why `initialize.instructions` is *not* served yet: the proposed text exists
([`server-instructions.md`](server-instructions.md)), the deployed Worker does not return it, so a card
claiming it would describe an unobserved capability. The experiment in
[`evaluation-results.md`](evaluation-results.md) tests the text before anyone ships it.

## 6. What the contract still does not do

These are observations from the agent runs recorded in
[`evaluation-results.md`](evaluation-results.md), not preferences:

1. **`get_*` tools accept only the bare key.** `search` returns `record_id` as `collection:id`, but
   `get_block`, `get_software`, `get_journey`, `get_gap` and `get_requirement` reject that form. In the
   recorded runs, `get_journey` and `get_software` failed on `journeys:…` and `software:…` arguments
   and then succeeded with the bare key. The cost was retries and, in one run, a documented limitation
   in the final answer. An agent should not have to learn two id conventions for one server.
2. **Unbounded payloads.** `get_health` with no argument returns all 47 records, including raw
   GitHub observation blobs: 360,650 bytes pretty-printed. `get_technical_profile` for
   `open-concept-lab` is 55,116 bytes; `get_evidence` for `blocks:terminology` is 38,770 bytes. There is
   no per-call size bound and no truncation flag, so a client cannot tell a complete answer from a cut
   one. OLN's server refuses a result above a documented size and reports `truncated`; OCC could apply
   the same interface without copying its implementation.
3. **Raw provider payloads are returned to models.** Health records embed the whole GitHub repository
   object, which is provenance for a collector, not an answer for a reader. The useful fields are the
   score, band, coverage, freshness and observations. Excluding the raw blobs from tool responses
   would cut the largest call by roughly 90% without losing evidence, because the data file keeps them.
4. **Pretty-printed JSON.** Compact serialisation is 66-88% of the pretty size for the measured calls
   (for example `search` 4,015 vs 5,551 bytes). This is a formatting choice, not a safety feature.
5. **No argument validation messages.** `get_software {}` returns "unknown software id" rather than
   naming the missing required argument, which invites a retry loop.
6. **Error codes are in-band only.** An `isError` result is right for the model, but a client cannot
   distinguish a bad argument from a server fault by JSON-RPC code. OLN documents `-32602` for bad
   arguments; OCC uses it only for resource reads.

Items 1-5 are small, testable changes with measured benefit. None is implemented here: each changes
what the deployed endpoint does, and the evidence for the change is in this note and in the run logs
rather than in a deployed comparison. They are candidates for a reviewed change with a redeploy, not
for an unreviewed commit.

## 7. Limits

- The parity test proves the two transports agree on the tested cases with the repository's data. It
  does not prove that either matches the deployed Worker on the same date; only
  `python3 tools/check_live.py` does that, and only for the checks it contains.
- The contract says nothing about clinical correctness. A correct `get_requirement` response is a
  faithful copy of a draft requirement, not evidence that the requirement is right.
- The tool set is small by design. A consolidated retrieval tool was **not** added: OCC's
  `get_related`, `get_evidence` and `compare_software` already cover the recorded retrieval patterns,
  and the measured problem was payload size rather than missing composition. Section 6 is the evidence
  for that judgment.
