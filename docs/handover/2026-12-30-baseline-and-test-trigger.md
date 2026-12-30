# Handover: approved baseline and one test run for each pull request

Date: 2026-12-30. Status: merged in
[#213](https://github.com/mgifford/occ/pull/213). Follows [#212](https://github.com/mgifford/occ/pull/212).

## What changed

- **Baseline.** #212 merged before its content-preservation comparison was approved, so two tests failed
  on `main`. Mike Gifford approved it on 2026-12-30, and it was promoted as
  `occ-preservation-2026-12-30-names-and-diagram-links`
  ([approval](../content-design/baseline-approvals/2026-12-30-names-and-diagram-links.json)).
- **MCP smoke test.** `.github/workflows/mcp.yml` now runs on pushes to `main`, on pull requests and by
  hand. It used to run on every push to any branch as well, so each pull request ran it twice.

## Effect to know about

A branch without a pull request no longer runs these tests automatically. Open a pull request, or start
the workflow by hand from the Actions page.

## Verification

- The approval's digests matched the regenerated comparison before promotion.
- All evidence tests pass locally.

## Outstanding

- On `main`, three workflows still rebuild the site.
- Unneeded Worker deployments were stopped later: see the
  [deployment and policy handover](2026-12-30-worker-deploys-and-policies.md).

## Lessons learned

- Run each check once for each change — [full entry](../lessons/2026-12.md#run-each-check-once-for-each-change-2026-12-30)
