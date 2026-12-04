# Manual review plan: accessibility, visuals and patient reading

Status: plan, 2026-12-05. No manual test has been executed. Automated scans are not a substitute.

## Scope

Pages: index, journeys, adoption, architecture, building-blocks, software, sandbox, assurance, gaps,
community, 404. Assets: 24 SVGs (illustrations and diagrams). Flows: journey reading, software
filtering, substitution planner, disclosure toggles, dark mode, forced colors, print.

## 1. Assistive-technology matrix

| Environment | Why | Minimum tasks |
| --- | --- | --- |
| NVDA + Firefox (Windows) | Common desktop screen reader | Read a journey; use the software filter; open a disclosure |
| VoiceOver + Safari (macOS/iOS) | Platform screen reader | Navigate headings/landmarks; read the health table |
| Keyboard only | No pointer | Skip link, nav, filters, planner, disclosures, focus visibility |
| Zoom 200% and 400% / reflow at 320px | Low vision | No horizontal scroll except data tables |
| Forced colors (Windows high contrast) | Colour overrides | Text and controls remain distinguishable; SVGs remain legible |
| Reduced motion | Vestibular | No unexpected movement |
| Print | Clinic/paper use | Content readable; link URLs where useful |

Record browser, OS, AT version, page, task, result (pass/fail/blocked), severity and evidence.

## 2. Visual review of themed SVGs

For each of the 24 assets, in **light, dark and forced-colors**:

- [ ] Title and description match the rendered content.
- [ ] No white text on a light surface, or dark text on a dark surface.
- [ ] White icons/shapes remain visible; card surfaces are distinguishable from the page.
- [ ] Lines, arrows and borders remain visible without relying on colour alone.
- [ ] Labels do not overlap at 320px or when zoomed.
- [ ] Text remains readable in print.
- [ ] Full-size SVG opens and matches the embedded version.

The automated guard only checks that title, description and theme rules exist; it cannot judge
legibility or balance.

## 3. Patient and caregiver reading

Use a small, diverse group. Do not collect medical information.

- Explain the purpose and the limits; obtain consent.
- Offer digital, telephone, in-person and printed participation.
- Compensate time and cover access costs (interpretation, transport, data).
- Ask task-based questions: What happens next? Who owns this? How would you correct an error? What
  would you do without a smartphone?
- Record confusion, burden and trust signals separately from feature preferences.
- Do not call it co-design unless participants influenced decisions.

Stop if someone discloses personal health information; do not record it.

## 4. Clinical and terminology review

- Clinician: referral/result ownership, correction workflow, safety language.
- Terminologist: terminology capability profiles, binding lifecycle, synthetic fixtures.
- Privacy/accessibility: caregiver scope, sensitive information, access history.

## 5. Severity and disposition

| Severity | Meaning | Action |
| --- | --- | --- |
| Critical | Prevents a core task, or creates a safety/privacy risk | Fix before release; do not offset with other passes |
| Serious | Task possible but error-prone or inaccessible | Fix or document a dated waiver |
| Moderate | Friction or confusion | Queue with owner |
| Minor | Cosmetic | Backlog |

No aggregate score. A high technical pass cannot compensate for a critical failure.

## 6. Record template

```
Date:
Reviewer:
Environment (OS, browser, AT/version):
Page/asset:
Task:
Result: pass / fail / blocked
Severity:
What happened:
Expected:
Evidence (screenshot/log, no personal data):
Owner and due date:
```

## 7. Exit criteria

- No open critical findings.
- Serious findings fixed or waived with a named owner and date.
- At least one screen-reader pass per major flow.
- Every SVG reviewed in all three colour modes.
- Patient/caregiver feedback recorded and linked to changes or declined with reasons.
