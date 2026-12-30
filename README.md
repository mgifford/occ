# Open Care Commons (OCC)

**Discussion draft v0.3.** Independent concept for person-centred, federated digital health infrastructure. Not an official initiative of any referenced organization. No certification, endorsement or live clinical service is claimed.

The site draws on the GovStack specification, marketplace, testing and learning approach and existing clinical standards. It proposes a way to adopt and combine those standards, not a new clinical or exchange standard. Start with one useful clinical service or component replacement, connect to existing infrastructure, and expand as evidence permits. It makes continuing choice the objective: independently governed clinical knowledge and interoperable, replaceable capabilities. **openEHR is the required OCC clinical information foundation, not a selectable alternative.** Conformant repository products, applications and suppliers may change. HL7 FHIR complements openEHR for exchange; SNOMED CT supports clinical terminology in both. Check terminology content licensing and national extensions independently of software licensing. Candidate technologies are intentionally not presented as proven drop-in replacements.

## Publish to GitHub Pages

The package contains generated HTML, local CSS, JavaScript and JSON. No package manager, external CDN, build step or server runtime is needed for hosting. All internal links are relative so the site works in a project subdirectory.

The public repository is [mgifford/occ](https://github.com/mgifford/occ). To publish a change from this directory:

```zsh
git init -b main                          # first time only
git add .
git commit -m 'Publish Open Care Commons discussion draft'
git remote add origin https://github.com/mgifford/occ.git   # first time only
git push -u origin main
```

Pages is configured with **Source: GitHub Actions**. The workflow in `.github/workflows/pages.yml` publishes the repository root on every push to `main`, so no build step or manual upload is needed. The expected URL is `https://mgifford.github.io/occ/` after the deploy job succeeds; check the Actions run rather than assuming a push is live.

Do not switch Pages to "Deploy from a branch" unless you also remove that workflow. Publishing is automatic only on `main`; changes on other branches stay unpublished.

## Deploy the MCP Worker

The MCP Worker (`workers/occ-mcp`, Cloudflare Worker name `occ-mcp`, config
`workers/occ-mcp/wrangler.jsonc`) is deployed by `.github/workflows/deploy.yml`:

- **Push to `main`:** deploys the Worker to production, but only when its own code changes
  (`workers/occ-mcp/`, `assets/knowledge-search.js` or the workflow). The Worker reads its data from
  the live site, so changes to pages or data need no deployment.
- **Pull requests targeting `main`** that change the same files: builds the project and uploads a preview version with
  `wrangler versions upload`; it does **not** deploy to production.
- **Manual:** open the repository's **Actions** tab, choose **Deploy Worker**, select **Run workflow**,
  pick the `main` branch and run it. With the GitHub CLI:
  `gh workflow run deploy.yml --repo mgifford/occ --ref main`.

The workflow stops if the `name` in `workers/occ-mcp/wrangler.jsonc` is not `occ-mcp`. It uses Node.js
24 in CI; Wrangler 4.174.0 requires Node.js 22.19 or newer, and Node 20 is end-of-life. The Worker has
one binding, a request rate limiter, and no runtime variables, secrets or custom domain. Pull requests from forks do not receive
repository secrets, so their preview upload is skipped.

### Required repository secrets

Add both under **Settings → Secrets and variables → Actions**:

| Secret | Value |
| --- | --- |
| `CLOUDFLARE_API_TOKEN` | A Cloudflare API token with **Workers Scripts: Edit**, scoped to the account below |
| `CLOUDFLARE_ACCOUNT_ID` | `2efd25dffa1634380086a92df2ab4884` |

Create the token in the Cloudflare dashboard under **My Profile → API Tokens → Create Token** using the
**"Edit Cloudflare Workers"** template, scoped to account `2efd25dffa1634380086a92df2ab4884`. Use a
long-lived API token, not the short-lived OAuth token from `wrangler login` (those expire and Cloudflare
rejects them as an invalid access token in CI).

With the GitHub CLI:

```zsh
gh secret set CLOUDFLARE_API_TOKEN --repo mgifford/occ
gh secret set CLOUDFLARE_ACCOUNT_ID --repo mgifford/occ --body 2efd25dffa1634380086a92df2ab4884
```

After any deployment, run `python3 tools/check_live.py` from the repository root to verify the live
Worker. The local OAuth alternative remains available: `cd workers/occ-mcp && npx wrangler login &&
npx wrangler deploy` (use Wrangler 4.174.0 or newer and Node.js 22.19 or newer; Wrangler 3 cannot read
`wrangler.jsonc`).

## Local development

```zsh
python3 tools/build.py
python3 tools/check.py
python3 -m http.server 8000
```

Schema validation is a separate development/CI check because it needs the `jsonschema` package; the
generator itself stays standard-library only:

```zsh
python3 -m pip install jsonschema
python3 tools/validate_schemas.py
python3 -m unittest discover -s tests/evidence -p 'test_*.py'
```

Visit `http://localhost:8000/`. Stop the server with Ctrl-C. Python 3.10+ is recommended. The generator uses only the standard library. Edit the data and/or source generator, then regenerate and commit all affected files. CI runs the build and fails if any generated HTML, API file or `data/catalogue.json` is stale.

The whole-site page search index in `pagefind/` is generated HTML-derived output. After changing
any generated page, refresh and commit it too:

```zsh
python3 tools/build_site_search.py
```

That step needs Node and `npx`; the ordinary Python build and the hosted site do not. CI also
checks that the committed bundle matches the pages. See [docs/site-search.md](docs/site-search.md).

The browser accessibility suite is development-only and is not needed to host the site:

```zsh
cd tests
npm install
npx playwright install chromium
cd ..
python3 -m http.server 8137 &
BASE_URL=http://127.0.0.1:8137 node tests/a11y.mjs
```

It runs axe-core on every page in closed and expanded states, checks reflow at 320px, the skip link, visible keyboard focus and the disclosure toggles. CI runs the same suite on every push and pull request (`.github/workflows/a11y.yml`).

## Content structure

- [AGENTS.md](AGENTS.md): working notes for AI agents — macOS/zsh command rules, Docker preflight and checkout checks, plus links to the authoritative docs.
- [docs/README.md](docs/README.md): documentation map — where handovers, durable lessons, reviews, assurance plans, ADRs and implementation plans belong.
- [docs/content-design/README.md](docs/content-design/README.md): Phase 0 and 0.1 content-design baseline — content inventory, versioned preservation baseline and observation, usability measurements, provisional needs, editorial findings and a prioritized, review-gated roadmap.
- `index.html`: vision and guiding principles.
- `journeys.html`: patient-centred journeys with building blocks, standards, failure modes and evidence status.
- `architecture.html`: Existing standards, clinical modelling, federation, localization, AI.
- `who-dpi-h.html`: generated WHO/ITU DPI-H alignment: seven goals, twelve candidate component mappings, OCC implementation choices, first-pass Appendix C functional requirement comparison, proposed coverage decisions, evidence limits and sources. This is an independent interpretation, not a WHO endorsement.
- `research.html`: proposed research agenda, working-paper records, methods and cited references. Not a results register or peer-reviewed publication venue.
- `building-blocks.html`: capability-first catalogue of GovStack, healthcare-specific and proposed OCC blocks, with the software mapped to each.
- `software.html`: software discovery view with licensing classification, block mappings, limitations and stable anchors.
- `sandbox.html`: illustrative substitution planner and a proposed maternal/community care journey. It never calls a clinical system.
- `assurance.html`: proposed conformance and evidence lifecycle.
- `adoption.html`: three adoption pathways, staged coexistence with existing systems, government preparation, modular procurement and continuing supplier stewardship.
- `gaps.html`: prioritized, provisional research and investment gaps.
- `community.html`: GitHub issue feedback, provenance and references.
- `data/transitions.json`: canonical transition principles, pattern library, starting conditions, deterministic planner rules, migration assurance dimensions, procurement packages, readiness dimensions and research questions. `schemas/transition.schema.json` and `schemas/transition-plan.schema.json` describe the guidance and generated candidate plans; `assets/transition-planner.js` implements the browser planner and `tools/transition_planner.py` the matching Python planner.
- `data/governance.json`: canonical patient-centred information-governance principles, information categories, dynamic authorization model, authorization lifecycle events, revocation classes, dated standards assessments, evidence model, procurement acceptance evidence, readiness dimensions and research questions. `schemas/governance.schema.json` describes it. The material is rendered on existing pages and exposed through the knowledge index and MCP; it is not a consent standard or legal advice.
- `data/research-programme.json`: proposed research agenda questions, working-paper metadata, cited contextual references and research methods, integrated from the 2026-12-16 research package and reconciled with current OCC records. `schemas/research-programme.schema.json` describes it. The material is rendered on `research.html` and exposed through the knowledge index and MCP; it is not a results register, systematic review, clinical guideline or legal opinion.
- `demo/migration/`: bounded synthetic legacy-to-openEHR/FHIR migration experiment, fixtures, illustrative template and contract, executable script `tools/migration_experiment.py`, and committed reconciliation evidence. `schemas/migration-evidence.schema.json` describes the report. No real patient information is included.
- `demo/authorization/`: bounded synthetic authorization-continuity experiment, fixtures, executable script `tools/authorization_experiment.py`, committed evidence and `schemas/authorization-evidence.schema.json`. It tests a local policy model only and includes denial cases; it is not a clinical system. The experiment is linked to proposed protocol OCC-AUTH-01 and research question OCC-RQ-P01.
- `demo/anc-pilot/`: ANC blood-pressure candidate mapping from the WHO ANC Digital Adaptation Kit to `openEHR-EHR-OBSERVATION.blood_pressure.v2`, candidate template contract, synthetic fixtures, AQL and the deterministic check `tools/anc_pilot.py`. The separate EHRbase preflight in `demo/anc-pilot/ehrbase/` passed on 2026-12-19 (6 EHRs, 5 compositions, 5 query rows over 3 distinct EHRs, draft AQL count 3); it uses a trimmed MIT-licensed vital-signs OPT, not the ANC-specific template. No clinical review was performed.
- `docs/research/openehr-on-sql.md`, `docs/research/healthcare-data-discovery.md`, `docs/research/dhcf-alignment.md` and `docs/adoption/migration-assets.md`: verified research notes and migration-asset guidance.
- `data/blocks.json`, `data/software.json`, `data/who-dpi-h.json`, `data/who-dpi-h-goals.json`, `data/who-dpi-h-review.json`, `data/who-dpi-h-sources.json`, `data/who-dpi-h-adjudication.json` and `data/assessments.json`: canonical records. The WHO records store source edition, layer, mapping rationale, review limits and an explicitly unreviewed Appendix C list; they are validated against the `who-*.schema.json` files. `data/software-health-diagnostics.json` records the last health collection attempt, including retained-after-failure and failed ids. `data/software-repositories.json` inventories every documented repository, its roles, duplicate membership and OHS component membership. `data/software-technical.json` records bounded language, manifest, build and deployment observations. `data/catalogue.json` is a generated consolidated export; `data/legacy/catalogue-0.3.0.json` is the frozen migration input.
- `schemas/`: JSON Schemas for block, software, assessment and WHO alignment records. `docs/data-format.md` documents the vocabularies and evidence rules; `CONTRIBUTING.md` explains submissions.
- `assets/illustrations/`: ten SVG diagrams. Their alt text, captions and text equivalents live in `data/illustrations.json`, which `tools/build.py` reads; edit the JSON rather than the generated HTML. Where a concept existed earlier as a CSS flow diagram, that simpler version is kept in a disclosure beneath the illustration.
- `compare.html`: side-by-side comparison of three illustrations and their simplified flow diagrams. Linked from those disclosures; not part of the main navigation.
- `docs/reference-implementations/`: EHRbase, DHIS2, Open Concept Lab and Snowstorm notes. `demo/ehrbase-dhis2/`: the reproducible demonstrator, with the executed EHRbase run captured in `evidence/run.json`.
- `skills/`: OCC-specific agent skills with a manifest and an explicit upstream trust boundary.
- `docs/profiles/`: healthcare profile notes for identity, consent, registries, information mediation and terminology, including T2 capability profiles and acceptance criteria.
- `docs/exchange/`: exchange-model assessment (X-Road, OpenHIE/OpenHIM and alternatives).
- `docs/adoption/`: transition readiness, change-plan template, patient charter and burden method.
- `docs/adr/README.md`: architecture decision index (0001–0010, reviewed 2026-12-19). `docs/adr/0005-dark-mode.md` and `0006-multilingual.md`: theme and locale decisions.
- `docs/assurance/manual-review-plan.md`: accessibility, visual and patient-review plan with severity and record templates.
- `docs/assurance/handover-test-design.md`: synthetic handover and data-quality test design.
- `docs/discoverability-plan.md`: planned SEO/AEO scope, non-goals and acceptance evidence.
- `docs/style-guide.md`: US English spelling standard and exceptions.
- `docs/assurance/assessment-programme.md`: neutral assessment routes for all software, with seven local automated API-test results (EHRbase pass, CaboLabs partial, HAPI FHIR pass, FerroEHR pass, OpenCR partial, Snowstorm pass, X-Road partial); none remains proposed. `docs/reviews/2026-12-21-cabolabs-lhr-retrieval.md`: the CaboLabs retrieval finding. `docs/assurance/occ-exchange-r001-test-kit.md`: the FHIR exchange kit.
- `docs/lessons/2026-12.md`: December 2026 retrospective and durable lessons; [lessons index](docs/lessons/README.md) lists all lesson records. `docs/handover/2026-12-18-fosdem-review.md`: FOSDEM review handover.
- `docs/reviews/fosdem-2027-healthcare-track.md`: review of selected FOSDEM 2027 Open Source Healthcare projects; CARE (Open Healthcare Network) and Open Hospital added as review-pending software candidates, and the separate Public Health Action Network CARE recorded as a research lead. `docs/handover/2026-12-18-fosdem-review.md`: the resulting handover, verification and lessons.
- `docs/reviews/2026-12-18-who-dpi-h-handoff-review.md`: WHO/ITU DPI-H handoff review, source corrections, implementation choices and outstanding review.
- `docs/reviews/2026-12-19-health-community-intake.md`: DPI-map health-community leads (OpenMRS, OpenELIS Global, Bahmni, CommCare, OpenSRP), verified repository findings, limits, and the pending OpenMRS follow-through.
- `docs/reviews/2026-12-20-opicalc-hms.md`: review of the OpiCalc HMS software submission — recorded as a pending proprietary hosted application, with no public HMS source repository found and only a `workspace` candidate mapping. `docs/handover/2026-12-20-opicalc-hms.md`: the change handover, verification and lessons link.
- `docs/reviews/2026-12-19-anc-logical-model-scoping.md`: source check for the ANC logical-model pilot — what the WHO SMART Guidelines IG and openEHR CKM actually provide, the LIMR-as-repository caveat and a candidate blood-pressure slice; no template or test yet.
- `docs/reviews/2026-12-08-community-health-audit.md`: Community Health and Technical Profile audit, evidence defects and staged plan.
- `docs/handover/2026-12-17-wrap-up.md`: session state, outstanding review, research stubs, deployment and branch cleanup, with an explicit Lessons learned section. `docs/handover/2026-12-16-patient-governance.md`: patient-centred information-governance handover, decisions, limits, tests and remaining human review. `docs/reviews/governance-audit.md`: audit of reusable OCC functionality and the smallest coherent extension. `docs/reviews/governance-evidence.md`: the standards and OLN evidence map, with verification and exclusion notes.
- `docs/research/research-package-reconciliation.md`: how the 2026-12-16 research package was reconciled, what was integrated or deliberately not integrated, and the remaining human review. Two proposed working papers are published as Markdown alongside [the research methods and review policy](docs/research/research-protocol.md).
- `docs/handover/2026-12-15-transition.md`: migration and transition handover, results and next steps. `docs/handover/2026-12-15-research.md`: research provenance, interpretation and validation handover. `docs/handover/2026-12-15-software-maturity-discovery.md`: software maturity, ecosystem discovery and clinical data adoption handover (PR #131). `docs/handover/2026-12-09.md`: previous evidence/MCP handover.
- `docs/reviews/implementation-inventory.md`: audit of existing capabilities, extensions, duplicate proposals omitted, dependencies and unverified claims.
- `docs/reviews/awaiting-review.md`: decisions needing maintainer review or approval, with recommendations.
- `docs/reviews/2026-12-08-v2-dry-run.md`: Internal v2 dry-run results and methodology decision points.
- `docs/reviews/fixture-matrix.md`: Evidence test matrix and the Kafka regression coverage.
- `docs/reviews/confidence-gate.md`: the manual clinical, accessibility, security, SEO and patient review gate.
- `docs/plans/patient-journey-illustrations.md`: illustrated journey pilot and remaining rollout.
- `GOVERNANCE.md`: roles, decision paths, review checklist, disagreement and deprecation.
- `docs/procurement/`: procurement and implementation guidance, including patient-experience criteria and open-contracting references, tied to requirements and evidence tiers. `docs/adoption/reference-configurations.md`: five proposed configurations.
- `docs/plans/diagrams.md`: diagram plan and accessibility rules. `assets/diagrams/`: published SVG diagrams.
- `docs/software/`: licence evidence backlog, the open-source health-snapshot method, the draft v2 Community Health methodology and dry-run scoring proposal, the bounded Technical Profile method, the Atlas evidence-exchange policy, DPG registry status and Open Health Stack (OHS/AIC) status.
- `docs/research/terminology-licensing.md`: verified licensing evidence, GPS limits and a rights checklist.
- `docs/software/catalogue-redesign.md`: Before/after evidence and component structure for the software catalogue.
- `docs/software/capabilities.md`: Capability evidence model, research rules and current coverage.
- `docs/software/govstack-compliance.md`: GovStack's Diia.engine candidate fit-gap, limits and how OCC records it separately.
- `data/glossary.json`: Acronym senses rendered at [glossary.html](glossary.html) and used for first-use expansions.
- `docs/glossary.md`: First-use definitions, glossary data and exclusions.
- `docs/anchor-links.md`: Stable heading fragments, permalink behaviour and reduced-motion handling.
- `docs/knowledge-search.md`: Shared lexical search, controlled vocabulary, typed relationships and static API endpoints.
- `docs/site-search.md`: Whole-site Pagefind page search, its result grouping, rebuild step, scope and limits.
- `docs/research/ai-ecosystem-fit.md`: OHS, AI Commons, Calibrate, Isaree and Indigenous AI Commons fit, limits and red lines.
- `docs/research/`: research notes, including CMS “Kill the Clipboard”, QR/SMART Health Link sharing, the patient-experience evidence base, migration research guidance and clinically led design. `data/research.json`: canonical one-source empirical research records with method, limits and review status. The proposed research agenda, working papers, cited references and methods are in `data/research-programme.json` and `docs/research/`; see `research.html`. `docs/adr/`: architecture decision records. `docs/upstream/`: technical proposals, provenance, corpus map and questions for upstream communities. `docs/roadmap.md`: phased plan with dependencies and acceptance evidence.
- `404.html`, `sitemap.xml` and `robots.txt`: GitHub Pages error page and discovery files. The 404 page uses absolute production URLs because it is served from arbitrary paths.
- `tools/health_snapshot.py`: manual GitHub metadata snapshot for the software health labels; the site build never calls GitHub.
- `workers/occ-mcp/`: read-only Cloudflare Worker MCP server over the public JSON (22 tools, 20 resources), with a Node smoke test and a GitHub Actions deployment workflow (`.github/workflows/deploy.yml`) that deploys on every push to `main`, uploads preview versions for pull requests and supports manual dispatch; see [Deploy the MCP Worker](#deploy-the-mcp-worker). Local `npx wrangler login && npx wrangler deploy` needs no API token. One shared tool contract in `workers/occ-mcp/src/service.js` is used by both the Worker and the local stdio server (`tools/occ_mcp.py`), with a parity test and a generated discovery card.
- `docs/mcp/`: the MCP contract, deployment history, connection profiles, evaluation design and results, demonstration library, and reviews of MCP Dojo and OLN. `tests/mcp/` holds the local/remote parity test; `tests/agent/` holds the non-CI agent evaluation harness and its guard test.
- `tools/evidence/`: shared repository identity, observation, HTTP and GitHub collection primitives, with fixture tests in `tests/evidence/`.
- `tools/build.py`: site generator. `tools/migration_experiment.py` runs the synthetic migration experiment; `tools/transition_planner.py` implements the deterministic rules. `tools/check.py` verifies local links, headings, image alternatives, illustration and sitemap coverage. `tools/validate_catalogue.py` checks identifiers, references, licensing evidence and GovStack/WHO coverage; `tools/repository_inventory.py` builds the repository/component inventory; `tools/validate_schemas.py` validates records against `schemas/*.json`; `tools/check_live.py` compares the deployed Worker with the live API; `tools/migrate_catalogue.py` is the reproducible one-time migration. `tools/monitor_sources.py` is an optional manual source check (availability and change markers); it never runs during the build. `assets/`: CSS, brand mark and progressive enhancement.

## Evidence policy

Every claimed candidate swap is unvalidated. A source-available repository may have production restrictions: notably FerroEHR states that its BSL 1.1 licence restricts some production use. Do not label it an unrestricted open-source option. DPG status and product maturity must be individually verified. Publish exact versions, requirement IDs, tests, outcomes and limitations before making a compatibility claim. Do not add sensitive clinical or community information to the repository. Preserve the distinction between official requirements and proposed OCC profiles.

## Inclusion and sustainability

See [ACCESSIBILITY.md](ACCESSIBILITY.md) for what has been tested, what has not, and how to report a barrier, and
[SUSTAINABILITY.md](SUSTAINABILITY.md) for resource use.

The site uses semantic HTML, native controls, a skip link, visible keyboard focus, responsive layouts, forced-colors support and readable static fallbacks. It uses system fonts and no tracking or remote assets. Every deploy runs `tools/check.py` (internal links, headings, alt text, illustration and sitemap coverage). Automated axe-core scans run in Chromium through Playwright on every page in closed, expanded and dark states, with 320px reflow, skip-link, focus and disclosure checks. They still cannot confirm screen-reader behaviour, real high-contrast settings, target size or a WCAG 2.2 AA conformance evaluation; manual assistive-technology review remains outstanding. Do not claim accessibility certification based on automated tests.

## Attribution and independent projects

Open Care Commons draws inspiration from Dan Goodwin's [MCP Dojo](https://github.com/dcgoodwin2112/mcp-dojo), particularly its approach to making interactions between AI agents and knowledge services observable, reproducible and understandable.

MCP Dojo provides an independent instrument for evaluating how agents discover digital health knowledge, interpret evidence, identify architectural requirements and recognize limitations. OCC describes its documented behaviour; it does not copy or bundle its code, and the two projects remain independently maintained. OCC does not claim that MCP Dojo or Dan Goodwin reviewed or endorsed OCC. Dan and Mike are colleagues at CivicActions developing complementary approaches to AI-assisted research and open source collaboration; that employment is not sponsorship of either project.

OCC also adapts methodology from [OLN](https://github.com/mgifford/oln), including attributed learning and one-contract-two-transports testing. The full register, including licensing status and what was and was not reused, is in `docs/attribution.md` and `THIRD-PARTY-NOTICES.md`.

## Feedback and licensing

Feedback is welcomed through [GitHub issues](https://github.com/mgifford/occ/issues). Third-party source links do not imply ownership or endorsement. No patient data is included. Do not publish earlier private working materials without reviewing them.

Copyright © 2026 Mike Gifford. The repository is dual-licensed by content type:

- **Code** — `tools/`, `assets/site.js` and workflow files: [GNU Affero General Public License v3.0 only](https://spdx.org/licenses/AGPL-3.0-only.html) (SPDX: `AGPL-3.0-only`). Full text in [`LICENSE`](LICENSE).
- **Content** — page text, generated HTML, JSON data and the SVG artwork: [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/) (CC BY-SA 4.0). Full text in [`LICENSE-CONTENT`](LICENSE-CONTENT).

Reuse of the content must credit "Open Care Commons, Mike Gifford", link to the licence, and indicate any changes. Adapted content must be shared under the same licence. The AGPL applies to the scripts, not to the prose or diagrams.
