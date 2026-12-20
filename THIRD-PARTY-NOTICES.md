# Third-party notices

OCC is authored by Mike Gifford and dual-licensed by content type: code under AGPL-3.0-only
(`LICENSE`) and content under CC BY-SA 4.0 (`LICENSE-CONTENT`). This page records third-party work
that OCC **references or has learned from**, and separately any work that is **included**. Nothing here
changes the licence of OCC's own material.

No third-party source code, schema, test suite, fixture or frontend component is included in OCC as a
result of the MCP evaluation work. The entries below are references and method attributions.

## MCP Dojo — Dan Goodwin

- Project: <https://github.com/dcgoodwin2112/mcp-dojo>; hosted replay: <https://mcpdojo.dev/>
- Revision examined: `595d0c88f77e027da1ca1b53734164c775d72189` (2026-10-08)
- Licence: **none declared at that revision.** The snapshot has no `LICENSE`/`COPYING` file,
  `package.json` is `"private": true` without a licence field, and the GitHub API reported
  `license: null` on 2026-12-09. Under default copyright no reuse rights are granted.
- Status in OCC: **not incorporated.** OCC does not bundle, vendor, fork or depend on MCP Dojo at
  runtime. Reading a public repository and describing its documented behaviour is not inclusion.
- What OCC credits: the idea of making agent interactions observable, append-only, reviewable and
  replayable, and of treating tool descriptions as an experiment surface. See
  [docs/attribution.md](docs/attribution.md) entries A1 and A2.
- No endorsement: MCP Dojo and Dan Goodwin have not reviewed, approved or endorsed OCC, and OCC does
  not represent them. Dan and Mike are colleagues at CivicActions; that is not sponsorship.
- If OCC later includes code, tests, a fixture or a recording, this notice must be updated with the
  written permission, the licence text, the copyright line and the upstream revision **before** the
  material is merged.

## Open Learning Network (OLN) — Mike Gifford

- Project: <https://github.com/mgifford/oln>
- Revision examined: `154393137eed4ae8f96eb2f754f55bef9a4433c7` plus uncommitted work
- Licence: AGPL-3.0-only (code) and CC BY-SA 4.0 (content), version 0.7.0
- Status in OCC: **method only, independently implemented.** OCC adapts OLN's attributed-learning
  practice and its one-contract-two-transports testing pattern; it does not include OLN code, records
  or schema. See [docs/attribution.md](docs/attribution.md) entry A3.
- Same author, separate project: OLN and OCC are independently maintained and neither publishes the
  other's records.

## Research Archive Template — Dan Goodwin (via OLN)

- Project: <https://github.com/dcgoodwin2112/research-archive-template>
- Revision and licence recorded in OLN's attribution register: `540083ad27bf6714876650100b4e146f596f823e`,
  MIT
- Status in OCC: **idea only, transitive.** OCC uses the known-answer evaluation shape that OLN
  attributes to this project; OCC did not read or copy the repository. See
  [docs/attribution.md](docs/attribution.md) entry A4.

## Included: ANC EHRbase preflight template — deak.ai

- Project: <https://github.com/deak-ai/openehr-mcp-server> (`resources/vital_signs_basic.opt`)
- Revision: `8ead786f9486426beb5ede1f57fe139c32f89e83` (2025-06-07)
- Licence: MIT, Copyright (c) 2025 deak.ai. The upstream licence text is included at
  [`demo/anc-pilot/ehrbase/template/LICENSE-UPSTREAM-vital_signs_basic.txt`](demo/anc-pilot/ehrbase/template/LICENSE-UPSTREAM-vital_signs_basic.txt).
- Status in OCC: **included as a modified derived template.**
  [`demo/anc-pilot/ehrbase/template/occ-anc-blood-pressure.v0.1.0.opt`](demo/anc-pilot/ehrbase/template/occ-anc-blood-pressure.v0.1.0.opt)
  removes the non-blood-pressure observation children, renames the template ID and UID and adds
  derivation metadata. It is a preflight harness executed in EHRbase 2.39.0 on 2026-12-19, not
  clinical guidance or an ANC template. See
  [`demo/anc-pilot/ehrbase/README.md`](demo/anc-pilot/ehrbase/README.md).
- Upstream SHA-256 of `vital_signs_basic.opt`: `2c8cebd75e361f132ab3d25ed22e79fc5e799f137679a14159ba82c020e715`.
- No endorsement: deak.ai has not reviewed, approved or endorsed OCC or this derivative.

## Included: Pagefind site search — Pagefind

- Project: <https://github.com/Pagefind/pagefind>; npm package `pagefind@1.4.0`; upstream tag `v1.4.0`
  at commit `8c3de15a6b5ab603985d98062e748463daf42d65`; npm integrity
  `sha512-z2kY1mQlL4J8q5EIsQkLzQjilovKzfNVhX8De6oyE6uHpfFtyBaqUpcl/XzJC/4fjD8vBDyh1zolimIcVrCn9g==`.
- Licence: MIT, Copyright (c) Pagefind. The upstream licence texts are included at
  [`docs/licenses/pagefind-LICENSE.txt`](docs/licenses/pagefind-LICENSE.txt) and
  [`docs/licenses/pagefind-LICENSE-vscode-ripgrep.txt`](docs/licenses/pagefind-LICENSE-vscode-ripgrep.txt).
- Status in OCC: **included as a generated search bundle.** `tools/build_site_search.py` runs the
  pinned Pagefind 1.4.0 CLI over generated OCC HTML and writes the unmodified JavaScript,
  WebAssembly, CSS and index files to [`pagefind/`](pagefind/). `assets/search-ui.js` calls the
  Pagefind browser API. The files are regenerated rather than hand-edited. No Pagefind source is
  forked, and no Pagefind UI is copied into OCC-authored components.
- No endorsement: Pagefind has not reviewed, approved or endorsed OCC.

## Referenced standards, registries and projects

OCC cites specifications and project pages (GovStack, openEHR, HL7 FHIR, SNOMED CT, LOINC, WHO, DHIS2,
OpenHIE, X-Road, the Digital Public Goods registry, the DPI Ecosystem Atlas and the software projects in
`data/software.json`). Those citations are references, not inclusions. Licence positions for software
records are recorded per record in `data/software.json`, with the method and evidence backlog in
`docs/software/licence-backlog.md`. Terminology content licensing is separate from software licensing;
see `docs/research/terminology-licensing.md`.

## Repository dependencies

The Python tooling declares no third-party Python packages; the build uses the standard library.
The published site includes the generated Pagefind 1.4.0 search bundle described above (MIT).
Regenerating that bundle needs Node and `npx`; it is a separate, optional post-build step. The
optional Worker's dependencies and their licences are in `workers/occ-mcp/package.json`; the
evaluation tooling uses Node's standard library only.

If a notice is missing or wrong, open an issue rather than editing another project's repository.
