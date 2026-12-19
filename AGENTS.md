# AGENTS.md — working notes for AI agents in OCC

Open Care Commons (OCC) is an independent discussion draft, not a clinical service or a standards
body. The authoritative guidance is in [`README.md`](README.md),
[`CONTRIBUTING.md`](CONTRIBUTING.md), [`GOVERNANCE.md`](GOVERNANCE.md) and the
[documentation map](docs/README.md). This file is a short environment and routing note; it does not
replace those documents.

## Environment

- **Primary development is on macOS with zsh.** Command blocks in this repository use `zsh`.
  Interactive zsh does not treat `# ...` as a comment unless `interactive_comments` is set, so do
  not put inline comments inside copy-paste command blocks. Put the explanation outside the block.
- **Docker** is Docker Desktop. For the ANC EHRbase preflight, start only `ehrdb` and `ehrbase`
  from `demo/ehrbase-dhis2` (no DHIS2 profile). `docker compose up -d` returns before the EHRbase
  API accepts connections; use `tools/anc_ehrbase_check.py` (it waits, default 120 s) or wait for
  the REST API. Stop and remove the disposable data with `docker compose down -v` when the run is
  done. Full runbook: [`demo/anc-pilot/ehrbase/README.md`](demo/anc-pilot/ehrbase/README.md).
- **Check where the checkout is before diagnosing a failure.** Another session may be using the
  checkout on a different branch with uncommitted work. Check `git branch --show-current`,
  `git status --short` and `git log origin/main`; use a separate
  [git worktree](https://git-scm.com/docs/git-worktree) for new work when the checkout is in use.
  Do not switch branches or discard someone else's changes.
- **A stale branch can look exactly like a failed system.** Confirm the checked-out commit contains
  the fix or contract being tested before debugging the service.

## Commands

From the repository root:

```zsh
python3 tools/build.py
python3 tools/check.py
python3 tools/validate_catalogue.py
python3 -m unittest discover -s tests/evidence -p 'test_*.py'
```

Schema validation needs `jsonschema`; the generator itself is standard-library only. The Node
suites for the MCP Worker, parity and knowledge evaluation live under `workers/occ-mcp/test.mjs`,
`tests/mcp/` and `tests/knowledge/`. Rebuild generated HTML/API output when data changes.

## Evidence and claims

- Read [`docs/README.md`](docs/README.md) for where records belong, and
  [`docs/reviews/awaiting-review.md`](docs/reviews/awaiting-review.md) for standing review gates.
- Keep `proposed`, `candidate`, `not-reviewed`, `synthetic` and `not tested` states explicit. A
  candidate mapping, a synthetic fixture or a plumbing preflight is not clinical validation,
  conformance evidence or WHO endorsement.
- Record the source edition, retrieval route/date, digest, licence and limits of upstream
  artefacts. Do not silently correct a source's range, definition or code.
- Where a step needs a clinician, terminologist, accessibility tester or named reviewer, record the
  question and stop rather than filling the gap with more unreviewed content.
- Do not contact upstream projects or open upstream issues without the maintainer's approval.

## Change close-out

Each change needs the dated handover and its durable lessons entry in the same pull request. Use
the [handover guide](docs/handover/README.md) and [lessons index](docs/lessons/README.md). The
[ANC pilot lesson review](docs/lessons/anc-pilot.md) records the practices learned from the
2026-12-19 requirement-provenance and ANC work. Durable lessons belong in `docs/lessons/`, not in
issue bodies or issue comments; an issue may link to the lesson file but is not the record.
