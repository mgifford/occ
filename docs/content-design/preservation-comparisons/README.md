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

Those decisions apply only to the archived observation. On main, the active
`occ-preservation-2026-12-20-main-166` baseline includes both reviewed results.
The Phase 1A/1B branch creates a new pending comparison; its immutable snapshot
is above and is not yet an approval.
