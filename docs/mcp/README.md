# OCC MCP: contract, evaluation and review

This directory records how OCC's read-only MCP knowledge service is defined, tested and evaluated, and
what OCC learned from independent projects. It is working material for a draft: read it as a record of
what was tried, not as a certification.

Start with the question you have.

| If you want to | Read |
|---|---|
| Know what the server exposes and how it is tested | [contract.md](contract.md) |
| See what was actually deployed and when | [deployment-history.md](deployment-history.md) |
| Try OCC in an MCP client, including MCP Dojo | [mcp-dojo-connection.md](mcp-dojo-connection.md) |
| Understand the evaluation design and health-specific criteria | [eval-scenarios.md](eval-scenarios.md) |
| See what an agent actually did, with measurements | [evaluation-results.md](evaluation-results.md) |
| Teach with three worked examples, without invoking a model | [demonstrations.md](demonstrations.md) |
| Know what OCC credits to whom, and what it may not copy | [../attribution.md](../attribution.md), [../../THIRD-PARTY-NOTICES.md](../../THIRD-PARTY-NOTICES.md) |
| Read a review of MCP Dojo as an instrument | [mcp-dojo-review.md](mcp-dojo-review.md) |
| Compare OCC's method with OLN's | [oln-capability-comparison.md](oln-capability-comparison.md) |
| See generalisable lessons prepared for OLN | [oln-candidates.md](oln-candidates.md) |
| Read the proposed (not served) server instructions | [server-instructions.md](server-instructions.md) |
| Read what went wrong and what I would do differently | [mcp-contract.md](../lessons/mcp-contract.md) |
| Pick up the work | [../handover/2026-12-09-mcp-evaluation.md](../handover/2026-12-09-mcp-evaluation.md) |

## What the server supports, and what it does not

| Activity | OCC MCP | Notes |
|---|---|---|
| Knowledge discovery (what OCC records exist on a topic) | Supported | `search`, `list_*`, `get_related` |
| Architecture planning (what OCC proposes, and where its boundaries are) | Supported as a description of a draft | Blocks, requirements and ADRs are records; they are not a validated architecture |
| Technical evaluation (what a candidate software record documents) | Partially supported | A record describes documented capability and measured observations; it is not a conformance test |
| Procurement qualification (is a supplier fit to contract) | Not supported | OCC has guidance and requirements, not assessments. Use them to write acceptance tests, not to qualify a supplier |
| Clinical implementation | Not supported | No deployment, no integration, no clinical workflow engine |
| Clinical operation | Not supported and out of scope | No patient data, no decision support, no medication or diagnostic function |

The same distinction in one sentence: OCC's MCP server helps a person or agent **find and read** what the
draft says, **compare** recorded evidence, and **notice** what is missing. It does not decide, treat,
certify or operate.

## The boundary this directory keeps

- OCC's MCP server is a **read-only knowledge service**. It has no patient data, no clinical
  credentials, no write access, no decision support and no model dependency.
- A retrieved record is **not** evidence about the world. A software record is not a conformance
  assessment; a Community Health score is not a quality or safety measure; a DPG, OHS or GovStack
  listing is not a compliance result; an accessibility file is not a WCAG result.
- An agent's answer, however fluent, is **not** a clinical, procurement or safety finding. Passing the
  mechanical evaluations in this directory does not establish any of those.
- MCP Dojo is an **independent instrument**. OCC does not bundle, fork or depend on it, and neither
  project endorses the other.
- No task in this directory redefines OCC's architecture. openEHR remains the required clinical
  information foundation, FHIR the exchange layer, and SNOMED CT the terminology basis, as recorded in
  `docs/adr/` and `skills/occ-architecture/SKILL.md`.
- OCC skills are plain repository files read by a person or agent, not MCP tools or resources.
  The manifest and routing fixtures describe how to find a skill; no MCP call installs, retrieves or
  executes a skill. No external skill becomes executable through this interface.

### GovStack mapping lookup

`get_govstack_mapping` is the one read-only mapping operation added for the GovStack work. It
looks up the reviewed Wallet or Document Management mappings by OCC requirement id, mapping id,
source key, or upstream requirement id/working label, and returns the exact source URL, edition,
revision, module, mapping status, affected journeys, evidence scope and unresolved limitations.
It reads only `data/catalogue.json` (the reviewed source and mapping registers) and never reads
monitor candidates, fetches a URL or accepts an arbitrary URL argument. Unknown ids return
`state: "unknown"`, and unknown arguments fail in-band. The scoped answer is explicit: a successful
vaccination-credential check is not authority to read the whole history; one issued document needs
its own exact-version grant. Example calls and deterministic evaluation cases are in
[`tests/mcp/govstack_mapping_eval.json`](../../tests/mcp/govstack_mapping_eval.json); the same
local projection is served by stdio and the Worker. Monitor operations are documented separately in
[`docs/upstream/govstack-monitor.md`](../upstream/govstack-monitor.md) and can be disabled without
changing MCP.

## Reproducing the checks

```sh
python3 tools/build.py                       # regenerate the site and API
python3 tools/check.py                       # links, headings, alt text, coverage
python3 -m unittest discover -s tests/evidence -p 'test_*.py'
node workers/occ-mcp/test.mjs                # Worker smoke test
node tools/mcp_card.mjs --check              # discovery card matches the contract
node tests/mcp/parity_test.mjs               # local stdio == Worker, 65 tool-call cases
node tests/knowledge/search_test.mjs         # original retrieval regression
node tests/knowledge/eval_test.mjs           # layered health cases + corpus invariants
node tests/agent/shim_test.mjs               # evaluation shim guard (no model calls)
python3 tools/check_live.py                  # deployed Worker vs static API and card
```

### After a data refresh

The 25 health cases, 17 governance cases and 10 research cases in `tests/knowledge/eval.json` are pinned
to the corpus snapshot they were written against (`2026-12-22`). Any refresh that changes `data/` dates, including the monthly snapshot PR and
the batch v2 evidence refreshes, moves the snapshot, and `eval_test.mjs` then fails until the cases are
re-pinned. That is deliberate: it makes someone confirm the expectations still hold. GitHub does not
start workflows for a pull request opened with `GITHUB_TOKEN`, so the monthly bot PR will not show
this failure; it would appear on `main` after the merge. Before merging a refresh:

```sh
python3 tools/build.py
node tests/knowledge/eval_test.mjs           # fix or update every failure that is not the snapshot pin
sed -i.bak 's/"snapshot": "2026-12-09"/"snapshot": "YYYY-MM-DD"/' tests/knowledge/eval.json && rm tests/knowledge/eval.json.bak
node tests/knowledge/eval_test.mjs           # must pass; then update the date in this section
```

Use the new snapshot from `api/summary.json` (`manifest.snapshot`) for `YYYY-MM-DD`.

The agent experiment is not part of CI: it needs a model, it is non-deterministic, and its raw runs are
kept outside the public repository. See [evaluation-results.md](evaluation-results.md) for the method
and the exact commands.
