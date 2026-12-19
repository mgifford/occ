# Handover: ANC EHRbase startup wait

Date: 2026-12-19. Scope: fix the preflight startup race seen when `docker compose up -d` is followed
immediately by the check. Status: in review. PR: [#155](https://github.com/mgifford/occ/pull/155).

## What changed

- Added `wait_for_ehrbase(client, wait)` to
  [`tools/anc_ehrbase_check.py`](../../tools/anc_ehrbase_check.py). It polls the EHRbase REST API
  until it answers (status below 500) before any other request, retrying `URLError`, `OSError` and
  `TimeoutError` (including `ConnectionResetError`) up to `--wait` seconds (default 120). Its
  `readiness` result is recorded in the evidence.
- Guarded the template-delete call: a connection error there is now recorded in
  `steps.template_delete` instead of aborting. The delete still returns 405 on EHRbase 2.39.0 and is
  not required for a pass.
- `main()` now catches `OSError`/`TimeoutError` as well as `URLError` and prints a short message.
- Added two tests: connection reset then 200 is retried; repeated failures raise `TimeoutError`.
- Updated the preflight README gotcha list and runbook: the runner waits for the REST API before its
  first request; `--wait 0` disables the wait.
- No template, AQL, evidence, data, requirements, WHO alignment or generated HTML/API output changed.

## Why

After #153 merged, a rerun on a stale branch was updated and then started with:

```zsh
docker compose up -d ehrdb ehrbase
python3 tools/anc_ehrbase_check.py
```

The script raised `ConnectionResetError: [Errno 54] Connection reset by peer` at the template
delete. `docker compose up -d` returns when the container starts; the Spring app was not accepting
connections yet. The previous retry logic only covered the later template upload, after the delete.
On a clean start the readiness wait took 7 attempts / 6.4 s.

## Verification

- Live sequence on 2026-12-19: clean `docker compose down -v`; `docker compose up -d ehrdb ehrbase`;
  immediately run the script (`--wait 120`). Readiness: 7 attempts, 6.4 s; template upload 201;
  6 EHRs; 5 compositions; row query 5 rows / 3 distinct EHRs; draft AQL count 3;
  `"passed": true`. Containers and disposable data were removed afterwards with
  `docker compose down -v`.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'`: 205 tests passed.
- `python3 tools/build.py` twice: deterministic; 432 knowledge documents, 5,384 relationships, 0
  orphaned references.
- `python3 tools/check.py`: 32 pages checked, 30 unique capabilities, 33 linked gaps; all local
  targets resolve.
- `python3 tools/validate_catalogue.py`: passed (30 blocks, 12 WHO components, 81 software, 5
  assessments).
- `python3 tools/validate_schemas.py` with `jsonschema`: 225 records across 22 schemas passed.
- `node workers/occ-mcp/test.mjs`, `node tests/mcp/parity_test.mjs`,
  `node tests/knowledge/search_test.mjs` and `node tests/knowledge/eval_test.mjs`: passed.
- Not run: accessibility suite (no HTML/API change), FHIR/terminology validation and clinical
  review.

## Outstanding

- The preflight still uses the trimmed MIT vital-signs OPT, emits initial readings only and counts
  3 EHRs with blood pressure while the synthetic cohort-restricted ANC.IND.7 numerator is 2.
- A real ANC-specific OPT, not-taken representation, LOINC bindings, validation ranges and cohort
  context remain unresolved; clinician/terminology review is still outstanding.
- The named-reviewer gap for the WHO/ITU DPI-H Appendix C crosswalk is unchanged: 63 rows
  `not-reviewed`, six decisions `proposed`, 25 rows unmapped, nine components unreviewed.
- Any checkout that still runs the old branch (before #153) will show the earlier failures; merge
  `origin/main` or use a checkout containing #153 and this fix.

## Lessons learned

The durable lessons are recorded in [docs/lessons/2026-12.md](../lessons/2026-12.md#anc-ehrbase-startup-race-2026-12-19). In short:

- `docker compose up -d` means the container started, not that the app accepts connections. Wait
  for the REST API before the first request; do not put retry logic only on a later step.
- Guard non-essential calls (the 405 template delete) so one expected rejection cannot abort a run.
- A readiness result (attempts, waited seconds) belongs in the evidence so a slow start is visible.
- Verify the fix with the exact failing sequence (immediate `up` then script), not only a pre-warmed
  server.

## Related records

- [EHRbase preflight README](../../demo/anc-pilot/ehrbase/README.md)
- [EHRbase preflight run handover](2026-12-19-anc-ehrbase-preflight-run.md)
- [EHRbase preflight staging handover](2026-12-19-anc-ehrbase-preflight-staging.md)
- [ANC blood-pressure pilot handover](2026-12-19-anc-blood-pressure-pilot.md)
- [Issue #139](https://github.com/mgifford/occ/issues/139)
- [December 2026 lessons](../lessons/2026-12.md)
