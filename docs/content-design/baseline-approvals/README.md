# Baseline approvals

This directory is for explicit, human-approved changes to the preservation
baseline. Normal inventory regeneration does not use it and never writes the
baseline.

An approval is a small JSON document, not an observation copy. It must name:

```json
{
  "baseline_id": "occ-preservation-YYYY-MM-DD",
  "previous_baseline_id": "occ-preservation-2026-12-20-main-168",
  "approved_by": "Named accountable reviewer",
  "approved_on": "YYYY-MM-DD",
  "decision": "approved",
  "justification": "What was reviewed, why the change is intended, and where the evidence is.",
  "observation_sha256": "the observation digest shown in the comparison"
}
```

The reviewer first runs `python3 tools/content_inventory.py`, inspects
`preservation-comparison.md` and the review decision, and supplies the current
observation digest. Then:

```zsh
python3 tools/content_preservation.py \
  --approve-baseline docs/content-design/baseline-approvals/<approval>.json
```

The command validates the identity fields, refuses a missing or mismatched
observation digest, archives the previous baseline under
`../preservation-baselines/`, and writes the next explicit baseline. Do not
create an approval merely to make a test pass; use a review decision for a
one-off accepted change and promote the baseline only when that is the intended
review outcome.
