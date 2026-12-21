# Phase 1D.1 Adoption task walkthroughs

Date: 2026-12-21. Environment: desktop Chromium 159.0.8154.6 at 1366×768,
starting from the built candidate at each task. This is a repeatable expert
desk walkthrough with a browser, not a think-aloud study or representative-user
research. The raw routes and outcomes are in
[task-walkthrough.json](task-walkthrough.json).

Each task was completed twice: from `index.html` through the existing
**Find your institution's starting point** link, and from direct arrival via
`adoption.html#adoption-entry`. “Open details” means activating the native
**More topics and all sections** summary. The two starting distances are not
counted as task interactions.

| ID | Reader question | Target reached | Route from Adoption | Direct arrivals | From home |
| --- | --- | --- | --- | ---: | ---: |
| T01 | Hospital retaining its existing EHR wants a starting point | `#starting-points` | On this page → Find a starting point | 1 | 2 |
| T02 | Institution wants a practical four-step pathway | `#first-step-pathway` | On this page → Follow the four-step pathway | 1 | 2 |
| T03 | Technical leader wants to replace a legacy component incrementally | `#strangler-fig-overview` | open details → Explore the Strangler Fig approach | 2 | 3 |
| T04 | Data team wants to improve infrastructure before replacing applications | `#data-first` | open details → Explore data-first modernization | 2 | 3 |
| T05 | Regional health authority wants to evaluate readiness | `#migration-readiness` | open details → Assess institutional readiness | 2 | 3 |
| T06 | Indigenous health organization wants authorization and governance guidance | `#authorization-readiness` | open details → All sections → Institutional readiness for patient-centred authorization | 2 | 3 |
| T07 | Procurement officer wants acquisition packages | `#modular-acquisition-packages` | open details → Plan procurement | 2 | 3 |
| T08 | Implementation team wants to understand migration patterns | `#pattern-library` | open details → All sections → Transition pattern library | 2 | 3 |
| T09 | Clinical leader wants to understand patient experience evidence | `#require-patient-experience-evidence` | open details → All sections → Require patient experience evidence | 2 | 3 |
| T10 | Supplier manager wants stewardship evidence | `#supplier-stewardship-require-continuing-evidence` | open details → All sections → Supplier stewardship: require continuing evidence | 2 | 3 |

## Result

- **10/10** tasks reached the expected existing section from both starting
  conditions.
- **10/10** were completable without search.
- The labels were accurate for their destination in all ten cases. The link
  labels describe the task where they differ from the destination heading.
- Possible wrong turns, recorded for review:
  - **T06:** the visible “Assess institutional readiness” topic leads to
    `#migration-readiness`, not authorization readiness. The accurate
    authorization link is in the expanded All sections list. The heading
    itself distinguishes the two readiness topics.
  - **T07:** procurement has three Adoption headings. The visible “Plan
    procurement” topic leads to modular acquisition packages; readers wanting
    migration or authorization procurement must use the named complete-list
    entries.
- For the other tasks, the matching section title, or the already-known
  Strangler Fig/data-first task phrase, made the path direct. The two primary
  links are available without expanding anything. The other tasks need one
  extra disclosure activation.

## Search remains available, but is not required

All **10/10** task-oriented queries returned `adoption.html` among the actual
Pagefind page results (not necessarily first), so the expected content remains
available through search as well. Queries and result paths are recorded in
`task-walkthrough.json`. The 12-query search evaluation keeps 11/12 expected
destinations in the top eight before and after (the same miss, “Avoid vendor
lock-in”); for “Clinical data portability”, Adoption moves from position 5 to
7 while remaining in the top eight. The 30-page Pagefind index still exists.
The search route was not used to complete any task.

## Limits

These are analyst-defined tasks and one expert's judgment of labels and wrong
turns. No participant was observed, no time-to-complete was measured, no
screen reader was available, and no claim is made that these are validated
institutional user needs. The wording comes from the existing provisional user
needs and the task brief.
