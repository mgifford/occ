# GovStack revision monitor lessons

Date: 2026-12-22. Evidence:
[phase 6 handover](../handover/2026-12-22-govstack-phase-6-monitor.md),
[monitor design](../upstream/govstack-monitor.md), issue
[#185](https://github.com/mgifford/occ/issues/185) and
[`tools/govstack_monitor.py`](../../tools/govstack_monitor.py).

1. **Separate observation from adoption.** `--refresh` fetches only configured public URLs; it
   writes candidates to a file or a dry-run report. Only a reviewed pull request changes
   `data/govstack-monitor-baseline.json`. Failure, timeout, rate limit, malformed metadata and
   missing file are failures, never a removal or withdrawal.
2. **Key by repository/source/revision.** A reused upstream requirement id must not collide across
   Wallet, Document Management or another repository. Compare one source at a time and retain
   source-specific context in every change.
3. **Compare normalised content, not formatting.** Snapshot statements are whitespace-normalised
   and hashed. Locator-only differences are moves; unresolved provisional labels are reported for
   review. There is one explicit next step per material change.
4. **Bound and explain the fetch.** Use host allow-listing, a timeout, response-size limit, bounded
   retries, conditional headers and a validated snapshot before comparison. Show failed fetches
   in a separate section and preserve the reviewed baseline.
5. **Use one managed issue, never auto-close a human issue.** Update only the marked section; keep
   human notes; suppress identical diff digests; close only the bot-owned labelled issue after a
   successful unchanged comparison. Mock the issue client in tests.
6. **MCP serves only the reviewed local projection.** `get_govstack_mapping` reads the reviewed
   catalogue/source/mapping records, rejects URLs and unknown arguments, returns explicit
   `state: "unknown"` for missing matches, and does not read monitor candidates. The scoped
   answer to a vaccination-credential question is a denial, not a product claim.
7. **Monitoring is independently disableable.** The workflow is gated by a repository variable;
   MCP, the static build and unit tests never depend on that variable or the monitor network path.
8. **A live run is evidence, not permission.** The 2026-12-22 live dry run found Framework moved
   to `426fcdc8` while Wallet and Document Management matched their reviewed revisions. It did not
   update the baseline or adopt the candidate.
