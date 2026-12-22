# Handover: GovStack phase 5 — accessible procurement and verification evidence

Date: 2026-12-22. Status: in review (unmerged). Branch: `govstack/phase-5-procurement`, stacked on
`govstack/phase-4-skills` (PR #203), #202, #201, #200 and #195. PR: [#204](https://github.com/mgifford/occ/pull/204). Worktree: `/tmp/occ-govstack-phase5`.

## What changed

- Added [`data/govstack-procurement.json`](../../data/govstack-procurement.json) with seven
  procurement evidence rows for both profiles: minimum disclosure, offline freshness, expired
  guardian authority, access to one certificate, corrections, portable export and supplier
  replacement. Each row names the requirement, patient need, upstream edition/module/level, OCC
  addition, applicability, buyer question, supplier deliverable, acceptance steps, expected result,
  links to mapping/test IDs where they exist, evidence reference, product/version (all null), date,
  evaluator relationship, limitations and next review.
- The evidence dimensions are separate: method (`synthetic`, `supplier-provided`, `local`,
  `independent-reproduction`, `manual-review`, `none`), outcome (`pending`, `pass`, `fail`,
  `inconclusive`, `justified-non-applicability`) and independence (`occ-local`, `supplier-self`,
  `independent`, `unknown`). Synthetic local passes are labelled as such; export and replacement
  have no phase 2/3 case and stay `pending` with acceptance steps as a proposed test. No supplier
  is qualified; there is no total score or ranking; Community Health is separate, including a
  fictional counterexample with strong community health and a failed privacy/access-control check.
- Added [`schemas/govstack-procurement.schema.json`](../../schemas/govstack-procurement.schema.json)
  and [`tools/govstack_procurement.py`](../../tools/govstack_procurement.py), integrated into
  `validate_catalogue.py` and `validate_schemas.py`. Added the generated procurement section to
  `adoption.html` and the `govstack_procurement` field to `data/catalogue.json`. The portable
  Markdown export is `demo/govstack-procurement/procurement-evidence.md`, generated from the same
  rows. HTML and export are tested to agree on IDs and outcomes.
- Added [`docs/procurement/govstack-procurement.md`](../../docs/procurement/govstack-procurement.md)
  and [`docs/procurement/govstack-accessibility-manual-scripts.md`](../../docs/procurement/govstack-accessibility-manual-scripts.md):
  nine manual scripts for keyboard and screen-reader disclosure, focus/error recovery, accessible
  authentication, plain language, translated instructions, no-QR/smartphone alternatives,
  accessible downloads and assisted privacy. All are `not-run`; WCAG 2.2 AA is the baseline and
  candidate criteria are not presented as verified. No issue #173 navigation check is marked
  complete. Updated the procurement guidance, roadmap, `llms.txt`, the adoption contents
  expectation and added the durable lesson.
- Added 13 offline tests in `tests/evidence/test_govstack_procurement.py`: missing evidence for a
  pass, incorrect independence, unsupported applicability, hidden failure, total-score rejection,
  unknown-stays-pending, no qualified supplier, HTML/Markdown agreement, manual checks not-run and
  counterexample separation.

## Verification

Run from `/tmp/occ-govstack-phase5` on 2026-12-22:

- `python3 tools/govstack_procurement.py --check` — 7 rows, 9 manual checks, no supplier qualified.
- `python3 -m unittest tests.evidence.test_govstack_procurement -v` — 13 passed.
- `python3 tools/validate_catalogue.py` — passed: 31 blocks (14 published GovStack), 12 WHO, 82
  software, 7 assessments.
- `python3 tools/validate_schemas.py` — 233 records across 26 schemas passed.
- `python3 tools/build.py`, `python3 tools/build_site_search.py`, `python3 tools/check.py` — passed
  (32 pages; Pagefind 30 pages; all local targets resolve).
- Full evidence suite — 433 tests, 2 expected content-preservation failures (baseline not
  promoted; stacked branch). One existing adoption-navigation test expectation was updated for
  the new section count (25 → 26) and passed.
- An attempt to run the existing `tests/a11y.mjs` after `npm install` failed before the first page:
  Playwright 1.65.2 expected `chromium_headless_shell-1255`, which was not installed, and the
  browser download timed out. The static page checks and semantic table markup pass; forced-colours,
  zoom, focus/AT and user testing remain outstanding. No accessibility validation is claimed.

## Outstanding

- No supplier is qualified; all non-synthetic evidence stays pending. Acceptance for export and
  replacement is a proposed test only. No real medical document, retention period, production
  integration or conformance claim exists.
- The nine manual accessibility scripts and all human assistive-technology, language and user
  review are not run. Issue #173 navigation checks are not complete. The preservation baseline
  approval is outstanding.

## Lessons learned

- Keep method, outcome and independence separate; no total score and no supplier qualification;
  generate HTML and Markdown from one structured set; leave manual accessibility checks not run.
  See [the durable lesson](../lessons/govstack-procurement-evidence.md).

## Related records

- [#184](https://github.com/mgifford/occ/issues/184) — phase 5; #179–#183 are its base.
- [Procurement evidence method](../../docs/procurement/govstack-procurement.md),
  [manual scripts](../../docs/procurement/govstack-accessibility-manual-scripts.md) and
  [generated export](../../demo/govstack-procurement/procurement-evidence.md).
- #185 remains open.
