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

## Automated gate — 2026-12-05

Run locally against the built site on `127.0.0.1:8199`, plus the live MCP endpoint and the weekly link-check workflow.

| Check | Result |
| --- | --- |
| `tools/build.py` / `tools/check.py` | Pass: 12 pages, local targets, fragments and duplicate IDs |
| axe WCAG 2.2 A/AA, 11 pages × light/dark | 0 violations |
| axe at 320px on `software.html` | 0 violations |
| 320px document reflow | 320/320 on all 11 pages |
| Forced-colors and print | No horizontal overflow on `software.html` |
| Theme control | Explicit light/dark applied; preference persisted; `aria-pressed` correct |
| Keyboard | Skip link first; DPG link gets a 3px focus outline; opens in a new tab |
| SEO/metadata | 11 unique titles/descriptions; canonical + JSON-LD URLs match; sitemap 11; robots/llms/MCP card present |
| MCP | 8 tools, 8 resources, health OK, GET `/mcp` 405, CORS present |
| Weekly links | 219 checked, 211 OK, 8 blocked, 0 broken |

**Finding fixed:** `.nutrition-badge` did not override `.health-score.strong` in forced-colors mode because of
selector specificity. The rule now uses `.health-score.nutrition-badge`; computed colours are Canvas/CanvasText.

**Scanner limits:** axe reports footer contrast failures under Chrome's forced-colors emulation even though
the rendered footer uses system colours; actual forced-colors rendering was checked visually. Manual screen
reader, real OS high-contrast, browser zoom and print review remain.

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
