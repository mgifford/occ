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
  the approved review candidate after the navigation refinement (157 added
  anchors, one modified stylesheet). Its exact
  [observation](phase-1c-navigation-refined-final-2026-12-21.observation.json) is
  archived. Mike Gifford accepted this comparison on 2026-12-21; the accepted
  decision is active in
  [`preservation-review-decisions.json`](../preservation-review-decisions.json)
  (id `phase-1c-navigation-refined-final-2026-12-21`). The baseline is not
  promoted.
- [`phase-1c-navigation-refined-2026-12-21.md`](phase-1c-navigation-refined-2026-12-21.md)
  and [`phase-1c-navigation-refined-2026-12-21.json`](phase-1c-navigation-refined-2026-12-21.json):
  the superseded first refinement candidate (157 added anchors), retained
  after CI exposed a Linux-font-width overflow in the combined 320 px text
  stress state. It was never approved.

Those decisions apply only to their archived observations. Mike Gifford
approved the final close-out comparison on 2026-12-20 and the explicit
`occ-preservation-2026-12-20-main-168` baseline was promoted; the previous
`occ-preservation-2026-12-20-main-166` baseline remains archived.
The refined Phase 1C navigation comparison is approved for merge review against
that same baseline. The earlier Phase 1C draft snapshot is superseded; no
baseline has been promoted.
