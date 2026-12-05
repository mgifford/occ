# Decisions awaiting review

Status: 2026-12-04. These items need the maintainer's review or approval. Work that does not depend on
them continues; nothing here is silently assumed approved.

## How to review

Each item states the decision, the recommendation, the consequence of delay and the evidence. Reply in
the PR or issue with approve / change / reject. Approval of a document does not approve external
contact, publication of restricted content or a claim of conformance.

| ID | Decision | Recommendation | If delayed |
| --- | --- | --- | --- |
| RV-01 | Merge PR #28, dark mode phase 1 | Merge; visual review can follow | Dark-mode work stays out of `main`; SVG phase 2 waits |
| RV-02 | Approve the patient charter as design objectives | Approve as draft, not rights | Homepage and journeys can proceed, but wording stays provisional |
| RV-03 | Merge PR #30, patient Stage 1 | Merge after homepage/journeys land | Patient work remains on a branch |
| RV-04 | Merge PR #29, terminology Phase 1 | Merge with licensing caveats | Terminology stays unmerged; T2 fixtures wait |
| RV-05 | Approve upstream contact (OCL, SNOMED International, EHRbase, DHIS2, OpenHIE) | Approve questions only; no commitments | Drafts remain unpublished; no external messages |
| RV-06 | Approve public-demo terminology policy | Synthetic or redistributable fixtures only | No terminology demo with real content |
| RV-07 | Approve patient criteria in procurement guidance | Approve as draft | Procurement remains technical-only |
| RV-08 | Approve public claims and evidence wording | Approve "proposed, not validated" framing | No outcome or conformance claims |
| RV-09 | Approve the research registry schema and publication rules | Approve; mark unverified figures as reported claims | Evidence section stays draft |
| RV-10 | Approve the PROM/correction demonstration scope | Approve scope; defer execution until Docker, licence and synthetic fixtures exist | No clinical demo started |
| RV-11 | Deploy and test the OCC MCP Worker | Deploy with owner's Cloudflare account; test with Inspector | No remote MCP endpoint |
| RV-12 | Approve MCP data exposure and CORS policy | Confirm public-data-only, no auth, rate limits | Worker stays local |
| RV-13 | Visual review of 24 SVGs in light/dark/forced-colors and theme toggle | Check every asset; record failures | Theme claims stay provisional |
| RV-14 | Clinician review of clinically led design and handover scenarios | Sign off R001/R002 and four scenarios | No clinical confidence |
| RV-15 | Decide AI-crawler training policy and Search Console verification | Explicit allow/disallow decision | SEO/AEO incomplete |
| RV-16 | Patient/caregiver reading and manual AT | Record comprehension, burden and AT findings | No patient-facing confidence |
| RV-17 | Review the illustrated-journey pilot before generating 13 more | Check pilot content, theme, alt/text, mobile and evidence status | Remaining pages stay unbuilt |

## Standing constraints

- Do not contact organisations or open upstream issues without explicit approval.
- Do not publish restricted SNOMED CT, national-extension or licensed translation content.
- Do not claim clinical readiness, co-design, endorsement or conformance.
- Do not use LinkedIn for feedback; GitHub issues remain the public channel.
- Human visual, assistive-technology and patient review happen later; they are not blockers for
  drafting, but they are blockers for claiming validation.

## Next actions that do not need approval

- Homepage, journeys, patient requirements and gaps (content only).
- Review-register and roadmap maintenance.
- Internal consistency checks and accessibility scans.
