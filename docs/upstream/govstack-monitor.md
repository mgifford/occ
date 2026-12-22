# GovStack revision monitor

Status: draft, 2026-12-22. This is an offline-capable comparison tool and an explicitly enabled
GitHub workflow. It never advances a reviewed pin, changes the static build or writes to an upstream
project.

The reviewed source register is [`data/govstack-sources.json`](../../data/govstack-sources.json).
The reviewed comparison baseline is
[`data/govstack-monitor-baseline.json`](../../data/govstack-monitor-baseline.json). It contains
three snapshots at the source-register revisions: Framework c125e243, Wallet 180a420b and Document
Management 3785bbd1, with 102 and 150 requirement items respectively plus modules, dependencies,
versions, capabilities and statuses. The baseline is reviewed content; a candidate never replaces
it automatically.

## Command examples

From the repository root:

```zsh
python3 tools/govstack_monitor.py --check-baseline
python3 tools/govstack_monitor.py --dry-run --fixture tests/evidence/fixtures/govstack-monitor/one-requirement-change.json
python3 tools/govstack_monitor.py --refresh --dry-run --state .cache/govstack-monitor-state.json
```

The fixture run produces the committed [dry-run example](../../demo/govstack-monitor/dry-run-one-requirement-change.md).
It shows the Wallet source key `govstack-wallet-beta-preview-180a420b`, requirement id `14` changing
level, one next action, affected OCC IDs, journeys, profiles, procurement rows and evidence needing
review. It performs no network access and no issue writes.

`--refresh` is the only network path. It reads only the configured URL list in
[`data/govstack-monitor.json`](../../data/govstack-monitor.json): raw metadata, requirement files and
the GitHub commit endpoint for Framework, Wallet and Document Management. Hosts are allow-listed.
The fetch applies a 20-second timeout, a 1,000,000-byte response bound, at most two retries and
conditional `If-None-Match`/`If-Modified-Since` requests when a state cache has headers. It never
executes retrieved code, instructions, links or workflow fragments. The static build, unit tests and
MCP request path do not import or invoke this network path.

## What is compared

Each snapshot is keyed by `source_key` and carries repository, specification, channel, revision and
displayed revision. A requirement has a stable key (id, provisional working label, or locator),
level, status, module, functionality, locator and a SHA-256 of normalised statement text. Comparing
two snapshots reports added, removed, changed, moved and unresolved requirement items; module
addition/removal and dependency/functionality changes; metadata version, maturity and capability
changes; locator moves and provisional-label uncertainty. Leading/trailing whitespace and line
wrapping are normalised, so formatting alone is not a substantive requirement change. A reused
requirement id in a different repository or source key cannot collide because comparison keys and
context are source-scoped.

Fetch failures, rate limits, timeouts, oversized responses and malformed metadata are reported in a
separate failure list. They never become removals: the reviewed baseline remains untouched. Every
material change carries one review next step. Impact references come from the reviewed mapping,
journey and procurement registers. The JSON report has a short digest; repeating an identical diff
does not produce a new notification. The issue writer replaces only the managed section between
`<!-- occ-govstack-monitor:start -->` and `<!-- occ-govstack-monitor:end -->`, and keeps human notes
outside it. It closes only the configured open issue that has the managed markers and the
`govstack-monitor` label after a successful unchanged comparison; it never touches a human issue.
Tests mock the issue client; no real issue or network call is made by the test suite.

## Weekly and manual triggers

[`.github/workflows/govstack-monitor.yml`](../../.github/workflows/govstack-monitor.yml) runs on a
weekly Monday schedule and on manual `workflow_dispatch` with a dry-run default. It has a single
concurrency group, `contents: read` and only the `issues: write` permission needed by the issue
step. It calls `--check-baseline` first, then `--refresh --dry-run`; the scheduled run passes
`--apply-issue`. The issue body comes from the same report and digest shown in the job summary and
uploaded artifact.

The workflow runs only when the repository variable `OCC_GOVSTACK_MONITOR` is `enabled` (and the
repository is `mgifford/occ`). Unset or change that variable to disable monitoring. This switch is
independent of MCP: no MCP tool, discovery card, deployment or request reads the variable or the
monitor's candidates. Missing optional Python parser packages affect only explicit `--refresh`.

## Reviewed PR process: advance a pin

1. Run `--refresh --dry-run`; read the change summary, source/revision links, affected OCC records
   and next steps. Optionally save candidate snapshots with `--candidate-out /tmp/govstack-candidate.json`.
2. If the candidate is accepted, a human opens a pull request that updates the source register
   observations and `data/govstack-monitor-baseline.json` to the reviewed snapshot and recomputes
   the affected mapping, procurement and test records. Do not use automated output as approval and do
   not adopt a draft automatically.
3. Run `python3 tools/govstack_monitor.py --check-baseline`, the offline tests, `python3 tools/build.py`,
   `python3 tools/check.py`, `python3 tools/validate_catalogue.py` and the full evidence suite. Record
   any dependent judgment that needs a named reviewer.
4. Roll back by reverting the reviewed baseline/source-register pull request (or restoring the prior
   baseline file in a new reviewed PR). The monitor then compares against that older snapshot again.
   Never keep a candidate baseline as a hidden shortcut to a rollback.

The monitor is a revision alarm, not an assessment. It does not decide whether a changed requirement
is adopted, withdrawn or clinically safe, and it never creates a source commit or upstream issue.
