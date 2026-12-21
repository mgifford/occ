# Phase 1A/1B close-out change register

Date: 2026-12-20. Status: **approved and baseline promoted by Mike Gifford**.

This register distinguishes the archived comparison reviewed for PR #168 from
the further changes in this close-out PR. The approval and baseline promotion
are recorded separately below.

## 1. Archived PR #168 review snapshot

- Baseline: `occ-preservation-2026-12-20-main-166`
- Observation: `0777a7324d396c7dc8555ff8f1de2e7b6df118feaf45f1e0ab94529cc1b35dff`
- Comparison: `0ef0a9571907fb197c07baee9999c745f4673f43f5ec3c442729003e2f9f2477`
- Summary: 234 added, 21 modified, 10 removed, 0 relocated; 31 require review
- Immutable snapshot:
  [`phase-1a-1b-review-2026-12-20.json`](../preservation-comparisons/phase-1a-1b-review-2026-12-20.json)
  and [`.md`](../preservation-comparisons/phase-1a-1b-review-2026-12-20.md)
- At review time no decision was bound to this exact snapshot; the merged
  main-branch MCP smoke test therefore stopped at
  `test_no_unreviewed_content_changes`. The later decision is bound only to the
  final observation below. The archived snapshot remains unchanged.

## 2. Close-out delta

The final proposed observation differs from the archived observation in exactly
six entries (0 added, 0 removed, 6 modified, 0 relocated, 6 requiring review).
The full machine record is [`closeout-delta.json`](closeout-delta.json).

| ID | Change | Before fingerprint → after fingerprint | Human explanation | Qualification changed? | Needs review? |
| --- | --- | --- | --- | --- | --- |
| C-01 | `adoption.html#first-step-pathway::li#2` | `d89fc9e1b1b2` → `bd7b57c3a4ce` | Remove the authored "Step 1:" prefix from "Identify one useful problem"; the top-level ordered step already receives its number from the component. | No text beyond the duplicate number removed | Yes |
| C-02 | `adoption.html#first-step-pathway::li#3` | `3fd7d9f0d1ef` → `533b81f9daea` | Remove "Step 2:" from "Understand current systems and clinical information". | No | Yes |
| C-03 | `adoption.html#first-step-pathway::li#4` | `d9100f5083f7` → `6c0e92ad98d5` | Remove "Step 3:" from "Evaluate one bounded service". | No | Yes |
| C-04 | `adoption.html#first-step-pathway::li#5` | `618a91fe5acf` → `54a579dbbce4` | Remove "Step 4:" from "Validate before expanding". | No | Yes |
| C-05 | linked resource `assets/site.css` | `11dce0252343` → `80540041ba47` | Scope `.steps` counters, card padding and ::before markers to direct `> li` children in the base and both dark-theme selectors. Keep descendant `min-width: 0` for the earlier 320 px reflow guard. | No | Yes |
| C-06 | linked resource `pagefind/pagefind-entry.json` | `ab3909925df5` → `981ce5bd4343` | Generated Pagefind entry data follows the changed page content. | No | Yes |

No page, public anchor, substantive section, citation, evidence qualification,
record, API contract or MCP resource was removed. The four step headings and all
nested questions remain; only the duplicated authored numbering changed.

## 3. Final approved preservation state

- Active baseline: `occ-preservation-2026-12-20-main-168` (approved and
  promoted; previous baseline archived)
- Final observation: `b8f95c0461903d15460ea93f0299623329a6f1d2fc8386f1c50ca97b05f14ef4`
- Final comparison: `603744dab85062b26211195c1306b6e5dd6a59a01416b86acd485d2df6290dbf`
- Summary: 234 added, 21 modified, 10 removed, 0 relocated; 31 require review
- Immutable proposed-state snapshot:
  [`phase-1a-1b-closeout-2026-12-20.json`](../preservation-comparisons/phase-1a-1b-closeout-2026-12-20.json)
  and [`.md`](../preservation-comparisons/phase-1a-1b-closeout-2026-12-20.md)
- Decision: `phase-1a-1b-closeout-2026-12-20`, approved by Mike Gifford on
  2026-12-20 and archived at
  [`phase-1a-1b-closeout-2026-12-20.decisions.json`](../preservation-comparisons/phase-1a-1b-closeout-2026-12-20.decisions.json)
- Baseline approval:
  [`2026-12-20-phase-1a-1b-closeout.json`](../baseline-approvals/2026-12-20-phase-1a-1b-closeout.json),
  applied with `tools/content_preservation.py --approve-baseline`

The 31 review-item identities are unchanged from the archived PR #168
comparison; four of their text hashes changed, and the CSS and generated
Pagefind entry hashes changed. The final comparison did not inherit a decision
from the archived snapshot: Mike Gifford approved the exact final comparison,
after which the previous baseline was archived and the new baseline became
active. The regenerated active comparison is empty.
