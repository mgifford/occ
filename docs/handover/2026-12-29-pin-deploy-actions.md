# Handover: pin the actions in the deploy workflow

Date: 2026-12-29. Status: in review. Branch: `claude/sleepy-planck-qg2001`. PR:
[#208](https://github.com/mgifford/occ/pull/208).

## What changed

- [`.github/workflows/deploy.yml`](../../.github/workflows/deploy.yml) now refers to each action by
  exact commit instead of a version tag. A tag can be moved to different code; a commit cannot.
  This workflow holds the Cloudflare API token.
- Each pin is the commit its tag pointed to on 2026-12-29, so the code that runs is unchanged:
  checkout v4.4.0, setup-node v4.4.0 and wrangler-action v3.15.0.
- Workflows that do not use the Cloudflare secrets still use version tags.

## Verification

- `python3 tools/check.py` passed.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'` — 447 tests passed.
- Not tested: a real preview upload or deployment. Those need the repository's Cloudflare secrets.

## Outstanding

- Pinned actions do not pick up fixes on their own. Someone needs to update the commits, or enable
  Dependabot for GitHub Actions.

## Lessons learned

No new durable lessons.

## Related records

- [Phase 6 monitor handover](2026-12-22-govstack-phase-6-monitor.md)
