# Confidence gate: what must be reviewed manually

Status: aspirational, 2026-12-05. Automated checks pass; no external sign-off is recorded. OCC is currently maintained by one person, so this is a target for invited review, not a gate that one person must satisfy before the draft can exist.

## Purpose

Before OCC continues building, these reviews decide whether existing claims and interfaces are safe to
extend. A pass is scoped to what was reviewed; it is not a certification.

## How this works now

The gate separates three things:

1. **Automated checks** — run on every build or weekly schedule; these are evidence of technical consistency, not usability or clinical safety.
2. **Maintainer review** — claims, sources, versions and limitations checked by the person maintaining the draft.
3. **External review** — clinicians, terminologists, disabled people, patient/caregiver groups and security reviewers. This is the part that is genuinely missing.

Until external reviewers join, record the gate as **aspirational**. Do not claim that clinical, terminology, patient or accessibility validation has happened.

## How to involve others

- Ask for a **bounded review**, not a general endorsement: one journey, one terminology fixture, one screen-reader flow or one MCP security question.
- Offer asynchronous review by issue or short call; publish a named reviewer only with consent.
- Recruit through clinical informatics and openEHR communities, SNOMED/LOINC/OCL forums, disabled technologists and accessibility groups, patient/caregiver organisations, and Cloudflare/MCP security communities.
- Compensate patient and disabled reviewers where resources allow; do not treat lived experience as free labour.
- Publish what was reviewed, by whom (with consent), what changed and what remains unknown.
- Start with three reviewers across different areas rather than waiting for a complete panel.

## Gate

| Area | What to review | Evidence required | Owner |
| --- | --- | --- | --- |
| Product claims | Every statistic, version, licence and integration claim | Source URL, date, population/denominator, limitation; unverified figures labelled | Maintainer |
| Clinically led design | Position, `OCC-CLINICAL-R001`/`R002`, handover scenarios | Clinician review; unsafe omissions; explicit unknown handling; indicator traceability | Clinician |
| Terminology | T2 profiles, fixtures, licences | Terminologist review; territory/edition rights; no restricted content in demos | Terminologist + maintainer |
| Accessibility | 24 SVGs in light/dark/forced-colors; theme toggle; 320px; print | Visual checklist; screen-reader notes; keyboard/zoom evidence | Accessibility reviewer |
| MCP Worker | Deployed `/mcp` and `/health`; no writes; data exposure | Inspector/playground test; CORS; session/error behaviour; rate-limit policy | Maintainer + security |
| SEO/AEO | Canonical, JSON-LD, sitemap, snippets, crawler policy | Validator output; Search Console (owner account); explicit training-crawler decision | Maintainer |
| Patient/caregiver | Homepage, journeys, correction, access channels | Task-based reading; comprehension, burden, trust; no medical data collected | Patient/caregiver panel |
| Governance/procurement | Patient criteria, open-contracting references, change plan | Named owner; legal/community review where required | Institution |
| Data freshness | Health/DPG snapshots, terminology editions, software versions | Checked date; stale data labelled | Maintainer |

## Automated gate — 2026-12-07

Run against the generated site and the repository checks after the glossary, assessment, Community Health
quality and sortable-table work.

| Check | Result |
| --- | --- |
| `tools/build.py` / `tools/check.py` | Pass: 29 generated HTML files, 28 indexable pages, local targets, fragments and duplicate IDs |
| axe WCAG 2.2 A/AA and best-practice, 28 indexable pages | 0 violations |
| 320px reflow, 28 indexable pages | 0 failures |
| Keyboard, skip link, focus and disclosure checks | Passed in the accessibility workflow |
| Forced-colours and print | Manual spot check only; the browser suite does not emulate these modes |
| Theme control | Verified manually: explicit light/dark, persisted preference, SVG swap and `aria-pressed` correct; not in the automated suite |
| Search | 18 regression cases, including capability and Boolean queries |
| MCP | Local and deployed: version 0.3.0, 19 tools, 15 resources including `occ://ohs-status`, technical and collection-status resources, the `ohs` field on `get_software`, and `data_fingerprint` in `/health` |
| JSON Schemas | 138 documents across 10 published schemas validate in CI |
| Evidence primitives | 33 fixture-driven tests: Kafka, HTTP 202/403/404/429/500, retries, identity, verified zero/False and retention |
| Live deployment | Worker fingerprint matches the live API; version 0.3.0, 19 tools, 15 resources, technical and collection-status resources, OHS field |
| Technical Profile | Apache Kafka measured/partial; 46 records explicitly not-measured; language and technology filters |
| Health snapshot | 44 of 47 scored; 47 records with coverage/provenance; release cadence and capped commit activity are observations; external channels/trackers are not zero; 11 registered DPGs |
| Glossary | 58 entries; first-use AQL architecture guard passes |
| Assessments | 5 proposed tests, all not tested; acceptance criteria required |
| SEO/metadata | 28 canonical pages; sitemap 28; robots, `llms.txt` and MCP card present. `llms.txt` previously linked a 404 `/openapi.json`; fixed to `/api/openapi.json`. Crawler policy: allow all, including AI crawlers |
| Weekly links | Workflow remains live; not rerun as part of this wrap-up |

**Findings fixed during this cycle:** duplicate Community Health landmarks, glossary-link contrast in dark
and tinted contexts, missing responsive table sorting, stale roadmap health counts, missing acceptance
evidence on proposed assessments, stale generated artifacts (now gated), an incomplete coverage list,
a broken `openapi.json` link and a Worker batch/SSE defect.

**Not verified:** manual screen-reader testing, real OS high-contrast review, clinical review, terminology
execution, Search Console, DHIS2 execution and patient/caregiver review. These remain open.

## Rules

- Any critical safety, privacy, accessibility or data-exposure finding blocks further claims in that area.
- A high score elsewhere cannot offset a critical finding.
- Record findings with environment, task, result, severity, evidence, owner and date.
- “No finding” is different from “not tested”. Mark untested areas explicitly.

## Target exit criteria (not a blocker for publishing the draft)

- No open critical findings.
- Serious findings fixed or waived with a named owner and date.
- Clinician sign-off on the clinical design and handover test design, or an explicit “not yet reviewed” label.
- One screen-reader pass per major flow and one visual pass per SVG colour mode.
- MCP Worker tested remotely with a real MCP client; no write capability.
- SEO metadata validated; crawler policy decided; no false snippet claim.
- Patient/caregiver feedback recorded and linked to changes or declines.
