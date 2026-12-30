# Handover: fewer Worker deployments, and two approved policy files

Date: 2026-12-30. Status: merged in
[#214](https://github.com/mgifford/occ/pull/214). Follows [#213](https://github.com/mgifford/occ/pull/213).

## What changed

- **Worker deployments.** `.github/workflows/deploy.yml` now runs only when the Worker's code, the shared
  `assets/knowledge-search.js` or the workflow changes. The Worker reads its data from the live site, so
  page and data changes need no deployment. In December, 5 of 55 updates to `main` touched its code.
  `tests/evidence/test_worker_deploy_paths.py` fails if the Worker imports a file the filter misses.
- **`ACCESSIBILITY.md`.** Mike Gifford approved it. The draft line is gone.
- **`SUSTAINABILITY.md`.** The leftover prompt and `TODO` markers are replaced with an owner, a review
  schedule, measurements and known costs.

## Decisions (Mike Gifford, 2026-12-30)

- Barriers can be reported only with a GitHub account. There is no other channel.
- Mike Gifford owns `SUSTAINABILITY.md` for now. Review it at least once a year, or every quarter.
- Stop deploying the Worker when nothing it uses has changed.

## Verification

- `main` has no required status checks, so a skipped deployment cannot block a pull request.
- Page sizes were measured on local files. Workflow figures come from the GitHub API.
- All evidence tests pass locally.

## Outstanding

- Review the Worker's request figures in Cloudflare. Limits were added later: see the
  [Worker limits handover](2026-12-30-worker-limits-and-health.md).
- The known costs listed in `SUSTAINABILITY.md`.

## Lessons learned

- Run each check once for each change — [full entry](../lessons/2026-12.md#run-each-check-once-for-each-change-2026-12-30)
