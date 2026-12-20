# Wrap-up: OpiCalc HMS pending software record

Date: 2026-12-20. Repository: `mgifford/occ`. Status: merged, deployed and verified live.
Wrap-up PR: [#167](https://github.com/mgifford/occ/pull/167).

[PR #166](https://github.com/mgifford/occ/pull/166) added the record and was merged as
`c8713565e10bbfaaa5d587fb9bd8c310aa998006` on 2026-12-20. The
[original handover](2026-12-20-opicalc-hms.md) remains the point-in-time record of the change.

## Final state

- The software catalogue has 82 records, including `opicalc-hms` as a pending, proprietary hosted
  `application`. It has no SPDX expression, an empty `repositories` list and an empty `standards`
  list. It is not counted as verified open source.
- `workspace` is the only block mapping, at `coverage: unknown`. The [review](../reviews/2026-12-20-opicalc-hms.md)
  records why the other six submitted mappings were not accepted.
- No public OpiCalc HMS source repository was found on 2026-12-20. The record treats source
  visibility as a dated observation separate from licensing, not as an open-source claim.
- The software card shows `Licence: proprietary · Review: pending`. The submitter disclosed a
  commercial interest; independent human review is still required before promotion from pending.
- The maintainer closed [issue #163](https://github.com/mgifford/occ/issues/163) with a link to
  PR #166. Closing the submission did not promote the record to reviewed.
- The Pages and Worker deployments completed for the merge commit. The live
  [software catalogue](https://mgifford.github.io/occ/software.html) includes the card, and the
  live software API exposes the pending/proprietary record.

## Verification

- Post-merge GitHub Actions runs all succeeded for `c871356`:
  [Deploy Worker](https://github.com/mgifford/occ/actions/runs/50670802551),
  [Deploy to GitHub Pages](https://github.com/mgifford/occ/actions/runs/50670802573),
  [MCP smoke test](https://github.com/mgifford/occ/actions/runs/50670802540) and
  [Accessibility tests](https://github.com/mgifford/occ/actions/runs/50670802608).
- `python3 tools/check_live.py` passed:

```text
site snapshot 2026-12-20 fingerprint 1e12d6c116e2
Worker occ-knowledge 0.6.0 · 22 tools · 20 resources · fingerprint 1e12d6c116e2
Live check passed.
```

- Public HTTP checks returned 200 for `/api/software.json`, `/data/software.json` and
  `/api/search-index.json`. The live software record has `review.status: pending`,
  `licensing.classification: proprietary`, no SPDX expression, no repository and one
  `workspace`/`unknown` mapping. The live card shows the proprietary licence label.
- The pre-merge checks remain recorded in the [original handover](2026-12-20-opicalc-hms.md):
  catalogue and schema validation, build/site checks, 206 evidence tests, knowledge and MCP suites,
  and the 31-page browser accessibility suite.
- Not tested: the hosted OpiCalc HMS service, customer agreement terms, manual
  assistive-technology use, or clinical/security/accessibility performance.

## Reflections and cleanup

- The merged topic branch `feat/opicalc-hms-record` was deleted locally and from `origin` after
  confirming PR #166 was merged. Local `main` was updated to `origin/main`; the separate
  `content-design/phase-0` worktree was left untouched.
- The useful distinction is between three independent facts: OCC can list a product, the product
  has a licence classification, and a source repository is publicly visible. None substitutes for
  another. Keeping `proprietary` prominent makes the catalogue honest without erasing a project
  that may later change.
- A precise display label matters. Before the renderer fix, a known proprietary record without an
  SPDX expression displayed "licence not verified". The wrap-up confirms the live card now uses
  the recorded classification. A future record can add a repository as dated source evidence
  without being mistaken for an open-source project.
- The record remains an intake lead, not an assessment. Its feature list is vendor-authored and
  the submitted block claims were too broad. Independent review and any additional mapping
  evidence are deliberately left open.

## Lessons learned

No new durable lessons. The
[proprietary software records and source visibility](../lessons/2026-12.md#proprietary-software-records-and-source-visibility-2026-12-20)
entry and the existing deployment-verification lessons still apply.

## Related records

- [PR #166](https://github.com/mgifford/occ/pull/166)
- [Software submission issue #163](https://github.com/mgifford/occ/issues/163)
- [OpiCalc HMS submission review](../reviews/2026-12-20-opicalc-hms.md)
- [Original handover](2026-12-20-opicalc-hms.md)
- [December 2026 lessons](../lessons/2026-12.md)
