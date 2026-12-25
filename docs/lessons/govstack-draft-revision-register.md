# GovStack draft-revision register lessons

Date: 2026-12-22. Evidence:
[GovStack phase 0 source register handover](../handover/2026-12-22-govstack-phase-0-sources.md),
[issue #179](https://github.com/mgifford/occ/issues/179) and
[`data/govstack-sources.json`](../../data/govstack-sources.json).

1. **A displayed revision is not a commit, a snapshot is not a file digest.** Record the short
   revision that a page displays, the full commit behind its link, the snapshot ID and its full
   sha256, and any digest of the actual reviewed bytes as separate fields. Do not expand an
   abbreviation by guessing, and do not copy the snapshot digest into a file digest field.
2. **Keep the surface that displayed a value.** On 2026-12-22 the beta index showed seven-character
   revisions while the page footer showed eight characters for the same commits. Record both the
   source surface and the disagreement rather than silently choosing the nicer-looking value.
3. **Make missingness a first-class value.** Use a small observation object with `present`,
   `missing`, `unknown` and `explicitly-absent` states and a note for each non-present value. A
   blank release date that the page calls "Not assigned" is explicitly absent, not unknown; a
   maturity value nobody states is unknown; a licence file that is not in the pinned tree is
   missing. The validator enforces that present values are non-empty and non-present states explain
   themselves.
4. **Put residual work where the gap is.** Gap G13 was not closed by adding three draft previews.
   Its residual work is a structured list rendered with the gap: published-page versions, the other
   13 building blocks, the framework licence, future preview rechecks and the change monitor. A
   partial observation is not a resolved gap.
5. **Keep the reviewed register static.** Builds and tests never fetch or rewrite it. A later change
   monitor must compare candidates with the last reviewed record, write new observations
   separately, and leave the baseline untouched when retrieval fails. The publication status and
   draft version are validated so a preview cannot be relabelled as a release.
