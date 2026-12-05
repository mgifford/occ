# Confidence gate: what must be reviewed manually

Status: open, 2026-12-05. No sign-off recorded. Automated checks are not a substitute.

## Purpose

Before OCC continues building, these reviews decide whether existing claims and interfaces are safe to
extend. A pass is scoped to what was reviewed; it is not a certification.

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

## Rules

- Any critical safety, privacy, accessibility or data-exposure finding blocks further claims in that area.
- A high score elsewhere cannot offset a critical finding.
- Record findings with environment, task, result, severity, evidence, owner and date.
- “No finding” is different from “not tested”. Mark untested areas explicitly.

## Exit criteria

- No open critical findings.
- Serious findings fixed or waived with a named owner and date.
- Clinician sign-off on the clinical design and handover test design.
- One screen-reader pass per major flow and one visual pass per SVG colour mode.
- MCP Worker tested remotely with a real MCP client; no write capability.
- SEO metadata validated; crawler policy decided; no false snippet claim.
- Patient/caregiver feedback recorded and linked to changes or declines.
