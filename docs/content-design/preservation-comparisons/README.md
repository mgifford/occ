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
  the immutable Phase 1A/1B review snapshot, with **31** items awaiting the
  maintainer's decision. This snapshot is not an approval.
- [`phase-1a-1b-closeout-2026-12-20.md`](phase-1a-1b-closeout-2026-12-20.md) and
  [`phase-1a-1b-closeout-2026-12-20.json`](phase-1a-1b-closeout-2026-12-20.json):
  the final proposed Phase 1A/1B close-out comparison, also with **31** items
  pending review. It includes the numbering repair and is not an approval.

Those earlier decisions apply only to their archived observations. The active
baseline remains `occ-preservation-2026-12-20-main-166`; neither the PR #168
snapshot nor the close-out snapshot has a recorded decision. The close-out
proposes `occ-preservation-2026-12-20-main-168` as the next baseline but has not
promoted it.
