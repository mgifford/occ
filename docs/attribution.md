# Attribution and method debts

Status: working register, 2026-12-09. Review it before publishing any derived work.

OCC's existing licensing work answers a different question from this page. `docs/software/licence-backlog.md`,
`docs/research/terminology-licensing.md` and `tools/validate_catalogue.py` answer **"what may OCC
redistribute, and under which terms?"** This page answers **"whose idea or method is this, and what did
OCC take from it?"** Both are needed; neither replaces the other.

The register shape and categories follow OLN's attributed-learning practice
(`docs/ATTRIBUTED-LEARNING.md` and `config/attribution.json` in OLN at
`154393137eed4ae8f96eb2f754f55bef9a4433c7`, plus uncommitted work). OCC uses the practice, not its
schema: no OLN record is copied, no shared data format is introduced, and the two repositories stay
independent.

## Categories

| Category | Meaning | Obligation |
|---|---|---|
| `idea` | OCC learned a concept or evaluation shape and implemented it in OCC's own vocabulary. | Credit the origin, name what was taken, state that no text or code was copied. |
| `methodology-adapted` | OCC adapted a documented procedure to its own corpus and review rules. | Credit the origin, name the differences, and keep the adaptation reviewable. |
| `code-reused` | OCC includes third-party code, whether copied or generated into the published site. | Retain the copyright notice, the licence text and the upstream revision; record the files. |
| `independent` | OCC reached a similar result without using the other project. | Say so plainly, so the comparison is not over read as influence. |

Entries A1–A5 are not `code-reused`. A6 records the generated Pagefind bundle included under its
MIT licence.

## Register

### A1 — MCP Dojo: observable, replayable agent interactions

| Field | Value |
|---|---|
| Upstream | MCP Dojo, Dan Goodwin — <https://github.com/dcgoodwin2112/mcp-dojo> |
| Revision examined | `595d0c88f77e027da1ca1b53734164c775d72189`, 2026-10-08 |
| Licence at that revision | **None declared.** No `LICENSE`, `COPYING` or equivalent file; `package.json` has `"private": true` and no licence field; the GitHub repository API reported `license: null` on 2026-12-09. Default copyright therefore reserves all rights. Not legal advice. |
| Category | `idea` |
| What OCC took | The evaluation stance: an AI interaction should be captured as an append-only sequence, reviewed as evidence of what was asked and returned, and kept distinct from evidence about the world. The separation between the client's recording and the server's knowledge. The habit of making tool descriptions an explicit experiment surface. |
| What OCC did **not** take | No source code, zod schemas, test suite, fixture, recording, prompt, CSS or frontend component. No replay engine, sequence diagram, context inspector or event-log schema. No vendoring or fork. |
| Where it shows in OCC | `docs/mcp/mcp-dojo-review.md` (review), `docs/mcp/evaluation-results.md` (recording and review method), `tests/agent/` (a logged tool-call shim, independently written, not MCP Dojo's schema), `docs/mcp/demonstrations.md` (review-before-publish rule). |
| Why this category | The debt is to a way of looking at agent interactions, not to an implementation. OCC's own log lines are a flat JSONL of tool arguments and sizes, deliberately not MCP Dojo's event model. |
| Reciprocal offer | Health-domain demonstration material, evidence-provenance examples, missing/stale-evidence examples and accessible text alternatives, if Dan wants them. Not submitted, not promised. |

Licensing consequence, stated once: until Dan publishes a licence or gives written permission, OCC
does not copy from MCP Dojo. Reading a public repository and describing its documented behaviour in
OCC's own words is not copying; republishing its files is.

### A2 — MCP Dojo: connection-profile configuration as an interface

| Field | Value |
|---|---|
| Category | `idea` |
| What OCC took | The *shape* of a documented connection profile: an id, a name, a transport (`streamable-http` or `stdio`), an auth type, and environment references for anything secret. OCC wrote its own profile file for its own servers. |
| What OCC did not take | MCP Dojo's parser, its zod schema, its personas, its OAuth machinery or its secret-handling code. |
| Where it shows in OCC | `docs/mcp/mcp-dojo-profiles.json`, `docs/mcp/mcp-dojo-connection.md`. |
| Verification | OCC checked each field against MCP Dojo's parser by reading `src/lib/profile-config.ts`; the profile was **not** executed inside MCP Dojo in this work. That limitation is repeated in `mcp-dojo-connection.md`. |

### A3 — OLN: attributed learning, one contract for two servers, and evaluation separation

| Field | Value |
|---|---|
| Upstream | Open Learning Network, Mike Gifford — <https://github.com/mgifford/oln> |
| Revision examined | `154393137eed4ae8f96eb2f754f55bef9a4433c7` plus uncommitted working-tree changes |
| Licence | AGPL-3.0-only for code and CC BY-SA 4.0 for content (`LICENSE`, `LICENSE-CONTENT`), version 0.7.0 |
| Category | `methodology-adapted` |
| What OCC took | The attributed-learning cycle and its guardrails; the "one machine-readable contract, both transports load it, one fixture corpus replayed by both suites" pattern; the distinction between retrieval evaluation and answer evaluation; the reflection that a deterministic known-answer set is enough to catch regressions; the vocabulary for recording provenance without inventing an event schema. |
| What OCC did not take | OLN's record schema, validator, build, claim model, federation code, research-bundle output shape, or its MCP tool set. OCC did not write into OLN and did not copy from OLN's gitignored `local/` directory. |
| Where it shows in OCC | `workers/occ-mcp/src/service.js`, `tests/mcp/parity_test.mjs`, `tests/knowledge/eval_test.mjs`, `docs/mcp/oln-capability-comparison.md`, this page. |
| Difference to keep visible | OLN models claims and evidence stance per claim; OCC models research records with findings, limitations and counterevidence. OCC did **not** add claim objects, and its evaluation reports do not map OCC `review_status` to OLN `verification`. |

### A4 — Research Archive Template (transitive, through OLN)

OCC uses the known-answer evaluation shape that OLN attributes to Dan Goodwin's Research Archive
Template (`tools/eval_search.py`, `queries/eval.jsonl`, MIT at revision
`540083ad27bf6714876650100b4e146f596f823e`, recorded in OLN's attribution register). OCC did not read
that repository directly. Category: `idea`. If OCC later uses it directly, add a first-hand entry with
the revision and licence verified first-hand, rather than relying on this transitive note.

### A5 — Not method debts

These are referenced upstreams, recorded in OCC's data with sources and versions, not influences on
OCC's own method: GovStack, openEHR, HL7 FHIR, SNOMED CT, LOINC, WHO, DHIS2, OpenHIE, X-Road, the DPG
registry and the DPI Ecosystem Atlas. Their treatment is governed by
`docs/software/evidence-exchange.md`, `docs/software/govstack-compliance.md` and the licences recorded
per software record.

### A6 — Pagefind: whole-site page search

| Field | Value |
|---|---|
| Upstream | Pagefind — <https://github.com/Pagefind/pagefind> |
| Revision | npm `pagefind@1.4.0`; upstream tag `v1.4.0` at `8c3de15a6b5ab603985d98062e748463daf42d65`; npm integrity `sha512-z2kY1mQlL4J8q5EIsQkLzQjilovKzfNVhX8De6oyE6uHpfFtyBaqUpcl/XzJC/4fjD8vBDyh1zolimIcVrCn9g==` |
| Licence | MIT, Copyright (c) Pagefind. Upstream texts: [`licenses/pagefind-LICENSE.txt`](licenses/pagefind-LICENSE.txt) and [`licenses/pagefind-LICENSE-vscode-ripgrep.txt`](licenses/pagefind-LICENSE-vscode-ripgrep.txt). |
| Category | `code-reused` (generated inclusion) |
| What OCC included | The generated Pagefind 1.4.0 search bundle in [`pagefind/`](../pagefind/): JavaScript, WebAssembly, CSS and index fragments. `tools/build_site_search.py` invokes the pinned CLI over generated OCC HTML and [`assets/search-ui.js`](../assets/search-ui.js) calls its browser API. |
| What OCC did not take | No Pagefind source was forked or hand-edited. Pagefind's own UI assets remain part of the generated bundle, but the OCC search page renders its own result markup with the core search API. |
| Where it shows in OCC | [`search.html`](../search.html), [`docs/site-search.md`](site-search.md), [`tests/a11y.mjs`](../tests/a11y.mjs), [`THIRD-PARTY-NOTICES.md`](../THIRD-PARTY-NOTICES.md). |
| Earlier examples reviewed | The maintainer's [ACCESSIBILITY.md](https://mgifford.github.io/ACCESSIBILITY.md/) site and [dpg-dpi-govstack-map](https://mgifford.github.io/dpg-dpi-govstack-map/) use Lunr.js. OCC kept its tested record-search engine and used Pagefind for rendered page text instead; see the reason in `docs/site-search.md`. |

## Independence and no-endorsement

- Dan Goodwin and Mike Gifford are colleagues at CivicActions. That employment is not sponsorship,
  endorsement or review of OCC, OLN or MCP Dojo by CivicActions or by either person for the other's
  project.
- MCP Dojo is independently maintained. OCC does not speak for it, does not modify it, and has not
  opened an issue, comment or pull request upstream.
- OLN is independently maintained. OCC publishes no OLN records and OLN publishes no OCC records.
- A shared method is not a shared schema, a partnership or interoperability. Nothing in this register
  implies that any proposed collaboration has been agreed.

## Reciprocal contributions (proposed, not agreed)

| Target | Candidate contribution | State |
|---|---|---|
| MCP Dojo | A health-domain demonstration recording set: openEHR/FHIR/terminology architecture, a procurement question, a referral-continuity question | Draft only (`docs/mcp/demonstrations.md`); no recording sent |
| MCP Dojo | Missing/stale evidence and historical-versus-current registration examples, as a profile or scenario pack | Proposal |
| MCP Dojo | Accessibility findings for the replay UI (no live region, no reduced-motion, no forced-colors rules, pointer-only drawer resize) | Recorded in `mcp-dojo-review.md`; **not** filed upstream |
| MCP Dojo | A small-model or local-model configuration note, since agent mode is Anthropic-only today | Proposal; not tested |
| OLN | Generalisable lessons: one contract two transports, contract drift detection, measured context cost of unbounded payloads, negation blind spots in automated claim checks | Drafted in `docs/mcp/oln-candidates.md`; nothing written into OLN |

## Review status

- Entries A1-A4 are `draft`. A person must confirm them before publication, and Dan should confirm the
  A1/A2 characterisation if OCC publishes it.
- The MCP Dojo licence status was verified on 2026-12-09 against the revision above; re-verify before
  relying on it.
- There is no automated enforcement of this register yet. That is a gap: a future change could adapt
  another project and not add an entry. A small validator, or a test that every `upstream` in this
  page has a revision, licence and category, would fix it. It is not implemented.
