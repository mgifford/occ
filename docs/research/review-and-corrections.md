# External review, right of response and correction process

> **OCC integration status (2026-12-16).** This is proposed editorial guidance integrated from the 2026-12-16 research package. No maintainer has adopted it, no named reviewer has approved it, and it creates no journal, certification or ethics-review claim. Archive source handles were mapped to `OCC-REF-*`; the [source register](../../research.html#source-register) retains the archive handles. See the [research agenda](../../research.html) and [reconciliation note](research-package-reconciliation.md).


Status: proposed, to be adopted through OCC's existing governance and CONTRIBUTING instructions.

## Roles

- Research author/curator: writes the study, records source scope, methods, AI assistance, funding and conflicts.
- Accountable reviewer: verifies material claim support and interpretation; must be a named human who agrees to attribution.
- Independent external reviewer: checks a specified subset (technical, clinical, rights, accessibility, methods, reproducibility or local context); independence and conflicts disclosed. A review does not imply organizational endorsement.
- Affected institution/software community: can correct factual details, offer evidence and respond to interpretation; has no veto.
- Maintainer/editor: triages, assigns a review owner, records disposition, publishes versions and corrections. Conflict: recuse or request independent reviewer. Lack of a qualified reviewer keeps the work proposed.
- Patient/community contributors: help shape research questions, methods and interpretation; document actual role with permission. Use CRediT [OCC-REF-039](https://credit.niso.org/) and GRIPP2 [OCC-REF-043](https://equator-network.org/reporting-guidelines/gripp2/) as useful references.

## Workflow

1. A working paper begins **proposed**. Sources, limitations, competing evidence, author/reviewer vacancy and explicit call for review appear beside results.
2. Provide a "Report an error or submit evidence" link using existing GitHub issue workflow. Include stable paper, version and claim IDs. Offer alternate accessible route through an existing maintainer-approved contact mechanism; do not invent an address or publish private correspondence. Ensure no authentication is required to read.
3. Triage: factual correction, evidence addition, critique, disclosure/licence, privacy/security, or methodological revision. For privacy/security issues, use existing private vulnerability reporting or a maintainer-approved private route. Never ask for patient/identifiable data or secrets in a public issue.
4. Assign accountable review and severity. A proposed service level is acknowledge within seven working days when capacity allows, no guarantee. Urgent safety/privacy concerns should be flagged for immediate appropriate human attention; do not rely on issue labels alone.
5. Check affected claim and source version; request clarification if necessary; prefer a reproducible fixture or primary link. Preserve uncertainty when conflicting evidence persists.
6. Publish the decision and reasoning: accepted / partly accepted / rejected with evidence / deferred pending evidence / withdrawn. Document scope, date, actual reviewer and conflict. Ask informed permission before naming an external human or using their affiliation.
7. For non-substantive edits, record in changelog; for material factual or interpretive change, publish a versioned correction linked to original text and update HTML/search/MCP and any exports, with date, old/new claim, rationale, evidence and implications.
8. For substantially unreliable work, append a prominent withdrawal/retraction notice, maintain a safe canonical tombstone with source/version/status and reason. Remove misleading claims from current searchable/MCP summaries; keep archived safe history separate and clearly flagged, not treated as active. Sensitive or unlawfully disclosed content must not be preserved publicly; coordinate history cleanup and notice safely. COPE [OCC-REF-045](https://publicationethics.org/sites/default/files/2025-09/retraction-guidelines-cope.pdf) is guidance to adapt, not a claim that OCC is a journal.
9. If a third-party source is corrected or retracted, revisit dependent claims and requirements; mark stale when appropriate. Inform upstream community where useful and permitted.
10. Update research question, linked gap and test proposal. Track unanswered questions without manufacturing resolution.

## Public review checklist

- [ ] Research question, scope and inclusion/exclusion criteria are explicit.
- [ ] Primary references exist; source locators, date and versions are precise.
- [ ] Distinguishes source facts, interpretation, hypothesis and experimental result.
- [ ] All figures have denominator, unit, context, date and current review approval under OCC's gate.
- [ ] Relevant counterevidence and uncertainty are visible.
- [ ] Candidate software roles, release, licensing scope and limitations are accurately described.
- [ ] Standards status and profile/version are pinned; no authority or entitlement claimed without evidence.
- [ ] Technical experiments include expected and actual results, skipped/not-run and failures.
- [ ] Clinical/safety/privacy/jurisdictional claims receive appropriate expert review.
- [ ] Patient and community authority, accessibility and inclusion are addressed.
- [ ] No restricted information, personal data or secrets.
- [ ] AI assistance is disclosed; named human takes accountability.
- [ ] Correct canonical links, version and accessible chart alternatives.
- [ ] Conflicts/funding/independence and contributor consent are documented.
- [ ] Reviewer name/scope/date are real, not inferred; otherwise mark proposed.

## Suggested issue template fields (adapt existing forms, do not overwrite)

Paper URL/ID and version; claim/section; type of issue; proposed correction or question; supporting public URL/locator; impact; conflicts or relevant relationship (optional); permission for attribution (optional). Add notice not to provide personal health records, access credentials or restricted data. Provide an accessible Markdown fallback if GitHub form is unavailable.

## Suggested correction record

    correction_id: stable ID allocated by repository
    publication_id: OCC-WP-xx (resolve canonical ID)
    affected_version: 0.x
    affected_claim: stable anchor
    report_link: existing issue or documented review, public when appropriate
    status: proposed/accepted/partly accepted/rejected/deferred/withdrawn
    summary: factual correction and rationale
    sources: source IDs and locators
    impact: records, tests, requirements, figures and MCP responses affected
    reviewer: null until real accountable review
    recorded_at: actual date
    published_version: null until released

Do not implement automatic publication on issue submission or AI-generated review.