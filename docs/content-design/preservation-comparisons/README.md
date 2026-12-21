# Preservation comparison archive

The current comparison is always in [`../preservation-comparison.md`](../preservation-comparison.md).
This directory keeps reviewed historical comparison reports that would otherwise
disappear when the active baseline is promoted.

- [`initial-main-2026-12-20.md`](initial-main-2026-12-20.md) and
  [`initial-main-2026-12-20.json`](initial-main-2026-12-20.json): the first
  comparison of the historical `occ-preservation-2026-12-19` baseline with
  current main at that time (PR #161 search changes).
- [`initial-main-2026-12-20.decisions.json`](initial-main-2026-12-20.decisions.json):
  the digest-bound decisions used to review that comparison before promotion.
- [`main-166-2026-12-20.md`](main-166-2026-12-20.md) and
  [`main-166-2026-12-20.json`](main-166-2026-12-20.json): the comparison after
  current main gained PR #166 (the pending OpiCalc HMS record).
- [`main-166-2026-12-20.decisions.json`](main-166-2026-12-20.decisions.json):
  the decision that accepted that upstream change before the next promotion.
- [`phase-1a-1b-review-2026-12-20.md`](phase-1a-1b-review-2026-12-20.md) and
  [`phase-1a-1b-review-2026-12-20.json`](phase-1a-1b-review-2026-12-20.json):
  the immutable Phase 1A/1B review snapshot with **31** items. No decision was
  recorded for this exact observation before it merged; the later decision is
  bound only to the final close-out observation.
- [`phase-1a-1b-closeout-2026-12-20.md`](phase-1a-1b-closeout-2026-12-20.md) and
  [`phase-1a-1b-closeout-2026-12-20.json`](phase-1a-1b-closeout-2026-12-20.json):
  the final Phase 1A/1B close-out comparison, with **31** approved items and the
  numbering repair. The digest-bound accepted decision is
  [`phase-1a-1b-closeout-2026-12-20.decisions.json`](phase-1a-1b-closeout-2026-12-20.decisions.json).
- [`phase-1c-navigation-2026-12-21.md`](phase-1c-navigation-2026-12-21.md) and
  [`phase-1c-navigation-2026-12-21.json`](phase-1c-navigation-2026-12-21.json):
  the superseded initial-draft Phase 1C navigation comparison (155 added
  anchors, one modified stylesheet). The exact
  [observation](phase-1c-navigation-2026-12-21.observation.json) is archived
  with it. No decision was recorded.
- [`phase-1c-navigation-refined-final-2026-12-21.md`](phase-1c-navigation-refined-final-2026-12-21.md)
  and [`phase-1c-navigation-refined-final-2026-12-21.json`](phase-1c-navigation-refined-final-2026-12-21.json):
  the previously approved pre-merge review candidate after the navigation
  refinement (157 added anchors, one modified stylesheet). Its exact
  [observation](phase-1c-navigation-refined-final-2026-12-21.observation.json) is
  archived. Mike Gifford accepted this comparison on 2026-12-21 against
  `occ-preservation-2026-12-20-main-168`; its decision is recorded in
  [`phase-1c-navigation-0f04c7e5.decisions.json`](phase-1c-navigation-0f04c7e5.decisions.json)
  (id `phase-1c-navigation-refined-final-2026-12-21`). After main advanced,
  this approval no longer matches the active baseline.
- [`phase-1c-navigation-refined-2026-12-21.md`](phase-1c-navigation-refined-2026-12-21.md)
  and [`phase-1c-navigation-refined-2026-12-21.json`](phase-1c-navigation-refined-2026-12-21.json):
  the superseded first refinement candidate (157 added anchors), retained
  after CI exposed a Linux-font-width overflow in the combined 320 px text
  stress state. It was never approved.
- [`phase-1c-navigation-post-main-merge-2026-12-21.md`](phase-1c-navigation-post-main-merge-2026-12-21.md)
  and [`phase-1c-navigation-post-main-merge-2026-12-21.json`](phase-1c-navigation-post-main-merge-2026-12-21.json):
  an intermediate comparison after merging `1a04c2e7` (PR #172) against the
  assessment-programme baseline; 157 added anchors, one modified stylesheet.
  It was superseded when main advanced to the CaboLabs baseline; no decision
  was recorded. Its exact
  [observation](phase-1c-navigation-post-main-merge-2026-12-21.observation.json)
  is archived. No new decision is recorded.
- [`assessment-programme-2026-12-21.md`](assessment-programme-2026-12-21.md) and
  [`assessment-programme-2026-12-21.json`](assessment-programme-2026-12-21.json):
  main's assessment-programme comparison that promoted
  `occ-preservation-2026-12-21-assessment-programme`; the accepted decision is
  [`assessment-programme-2026-12-21.decisions.json`](assessment-programme-2026-12-21.decisions.json).
- [`cabolabs-lhr-results-2026-12-21.md`](cabolabs-lhr-results-2026-12-21.md) and
  [`cabolabs-lhr-results-2026-12-21.json`](cabolabs-lhr-results-2026-12-21.json):
  main's CaboLabs LHR results comparison that promoted
  `occ-preservation-2026-12-21-cabolabs-lhr-results`; the accepted decision is
  [`cabolabs-lhr-results-2026-12-21.decisions.json`](cabolabs-lhr-results-2026-12-21.decisions.json).
- [`hapi-fhir-exchange-2026-12-21.md`](hapi-fhir-exchange-2026-12-21.md) and
  [`hapi-fhir-exchange-2026-12-21.json`](hapi-fhir-exchange-2026-12-21.json):
  main's HAPI FHIR exchange comparison that promoted
  `occ-preservation-2026-12-21-hapi-fhir-exchange`; its accepted decision is
  [`hapi-fhir-exchange-2026-12-21.decisions.json`](hapi-fhir-exchange-2026-12-21.decisions.json).
- [`ferroehr-lhr-2026-12-21.md`](ferroehr-lhr-2026-12-21.md) and
  [`ferroehr-lhr-2026-12-21.json`](ferroehr-lhr-2026-12-21.json):
  main's FerroEHR LHR and reproduction comparison that promoted
  `occ-preservation-2026-12-21-ferroehr-lhr`; the accepted decision is
  [`ferroehr-lhr-2026-12-21.decisions.json`](ferroehr-lhr-2026-12-21.decisions.json).
- [`phase-1c-navigation-cabolabs-review-2026-12-21.md`](phase-1c-navigation-cabolabs-review-2026-12-21.md)
  and [`phase-1c-navigation-cabolabs-review-2026-12-21.json`](phase-1c-navigation-cabolabs-review-2026-12-21.json):
  the approved comparison after merging main through `7bb3570b` (PR #174),
  against the CaboLabs baseline; **157 added anchors, two modified linked
  resources**, no removed or relocated content. Its exact
  [observation](phase-1c-navigation-cabolabs-review-2026-12-21.observation.json)
  is archived. The accepted decision
  `phase-1c-navigation-cabolabs-final-2026-12-21` is archived at
  [`phase-1c-navigation-cabolabs-final-2026-12-21.decisions.json`](phase-1c-navigation-cabolabs-final-2026-12-21.decisions.json).
  It applies to the CaboLabs comparison, not the HAPI or later baselines.
- [`phase-1c-navigation-hapi-review-2026-12-21.md`](phase-1c-navigation-hapi-review-2026-12-21.md)
  and [`phase-1c-navigation-hapi-review-2026-12-21.json`](phase-1c-navigation-hapi-review-2026-12-21.json):
  the previously approved comparison after merging main through `0af9981d` (PR #175)
  against the HAPI FHIR exchange baseline; **157 added anchors, two modified
  linked resources** (`assets/site.css` and `pagefind/pagefind-entry.json`), no
  removed or relocated content. Its exact
  [observation](phase-1c-navigation-hapi-review-2026-12-21.observation.json)
  is archived. The accepted decision `phase-1c-navigation-hapi-final-2026-12-21`
  is archived at
  [`phase-1c-navigation-hapi-final-2026-12-21.decisions.json`](phase-1c-navigation-hapi-final-2026-12-21.decisions.json).
  It applies only to the HAPI comparison, not the later FerroEHR or current
  Phase 1C navigation baselines.
- [`phase-1c-navigation-ferroehr-review-2026-12-21.md`](phase-1c-navigation-ferroehr-review-2026-12-21.md)
  and [`phase-1c-navigation-ferroehr-review-2026-12-21.json`](phase-1c-navigation-ferroehr-review-2026-12-21.json):
  the approved comparison after merging main through `892c159f` (PR #177) against
  the FerroEHR baseline; **157 added anchors, one modified linked resource**
  (`assets/site.css`), no removed or relocated content. Its exact
  [observation](phase-1c-navigation-ferroehr-review-2026-12-21.observation.json)
  is archived. The accepted decision `phase-1c-navigation-ferroehr-final-2026-12-21`
  is archived at
  [`phase-1c-navigation-2026-12-21.decisions.json`](phase-1c-navigation-2026-12-21.decisions.json).
  PR #171 merged as `b8e2b4c5` and the reviewed observation was promoted as
  `occ-preservation-2026-12-21-phase-1c-navigation`; the previous FerroEHR
  baseline is archived at
  [`../preservation-baselines/occ-preservation-2026-12-21-ferroehr-lhr.json`](../preservation-baselines/occ-preservation-2026-12-21-ferroehr-lhr.json).
  The regenerated active comparison is empty.
- [`phase-1d1-adoption-navigation-2026-12-21.md`](phase-1d1-adoption-navigation-2026-12-21.md)
  and [`phase-1d1-adoption-navigation-2026-12-21.json`](phase-1d1-adoption-navigation-2026-12-21.json):
  the initial Phase 1D.1 Adoption page-navigation candidate against the
  then-active `occ-preservation-2026-12-21-opencr-registry` baseline; **79
  added, 7 modified, 0 removed, 0 relocated; 7 require review**. Its exact
  [observation](phase-1d1-adoption-navigation-2026-12-21.observation.json) is
  archived with it. **Superseded** by the merge of main `2c2c29af`: retained
  for history, but not an approval candidate and no decision was recorded.
- [`phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.md`](phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.md)
  and [`phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.json`](phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.json):
  the refreshed Phase 1D.1 candidate after merging main `2c2c29af` (PR #189),
  against the active `occ-preservation-2026-12-21-snowstorm-xroad` baseline;
  **79 added, 7 modified, 0 removed, 0 relocated; 7 review items accepted**. Its exact
  [observation](phase-1d1-adoption-navigation-snowstorm-review-2026-12-21.observation.json)
  is archived with it. Mike Gifford approved this exact comparison on
  2026-12-21 as `phase-1d1-adoption-navigation-snowstorm-final-2026-12-21`;
  the approved observation was promoted as
  `occ-preservation-2026-12-21-phase-1d1-adoption-navigation` after PR #188
  merged as `18543da7`.

Those decisions apply only to their archived observations. Mike Gifford
approved the final close-out comparison on 2026-12-20 and the explicit
`occ-preservation-2026-12-20-main-168` baseline was promoted; the previous
`occ-preservation-2026-12-20-main-166` baseline remains archived.
The pre-merge, CaboLabs and HAPI Phase 1C decisions and main's earlier baseline
decisions apply only to their archived observations. Phase 1C merged as
`b8e2b4c5`; the FerroEHR review decision is archived and
the current active baseline is `occ-preservation-2026-12-21-phase-1d1-adoption-navigation`.
The previous Snowstorm/X-Road baseline is archived. The final accepted Phase 1D.1 decision is archived at
`preservation-comparisons/phase-1d1-adoption-navigation-2026-12-21.decisions.json`.
Its earlier OpenCR-baseline snapshot remains superseded.
