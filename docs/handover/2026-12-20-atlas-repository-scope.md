# Handover: Atlas import repository scope

Date: 2026-12-20. Status: **in review** for issue
[#162](https://github.com/mgifford/occ/issues/162). Branch:
`fix/issue-162-atlas-observation-scope`. Draft PR:
[#170](https://github.com/mgifford/occ/pull/170).

## What changed and root cause

The importer looked up local history by `metric` alone. Its flat
`local_observations` interface therefore could not represent two repositories
publishing the same metric such as `commits_12m`; the second would be read as a
repository identity change. This was verified in the importer code and tests.
The repository is an import/merge foundation with no production `merge_import`
caller and no Atlas data in the published catalogue, so this is not an observed
production incident and no live score is changed.

A second defect was in the no-previous branch: it accepted an incoming
observation before checking `ACCEPTABLE_STATES`. A failed first observation
could therefore become a recorded value; the state check only protected an
existing value.

The selected design is an explicit repository-scoped collection with a batch
adapter:

- `merge_import(local_observations, payload)` keeps the original flat,
  single-repository interface. It now requires the payload to contain exactly
  one repository and raises `ValueError` for a multi-repository payload.
- `merge_import_batch(local_by_repository, payload)` accepts one metric map per
  canonical repository ID and delegates each repository group to
  `merge_import` with an isolated map. It returns the same repository-scoped
  shape. Existing repositories absent from a payload are preserved; a solely
  failed new repository does not create an empty measurement collection.
- `validate_payload` now also checks the source is non-empty, observations are
  non-empty, repository IDs have a real forge/path (not just a prefix), and
  malformed scalar types do not crash validation.
- Accepted and rejected diagnostics identify `repository_id` and `metric`.
  Rejections retain incoming state, date and reason. This replaces the old
  metric-only `accepted` strings.
- The failure-state check now runs before a no-previous shortcut. Failed first
  observations are rejected with diagnostic evidence; a later valid observation
  can still fill an absent or failed metric.

Compatibility: existing flat single-repository calls still return one
metric-keyed map with the same overwrite/date rules and provenance fields. A
caller that previously passed a multi-repository payload to `merge_import` was
already in the undefined/colliding path and must now use the batch adapter.
Callers that read accepted diagnostic strings must use the structured records.
The public schema, catalogue, software scores, API and MCP resources were not
changed.

## Verification

- `python3 -m unittest tests.evidence.test_atlas -v`: **28 tests passed**.
  Fixtures use synthetic repos/values and cover two repos sharing a metric in a
  batch, multiple-repo batch merging, newer/older/equal observations, failed
  refresh and failed-first rejection, failure isolation, source/methodology/date
  and import provenance, invalid identities and malformed payloads, legacy
  single-repository behavior, and unmodified inputs.
- `python3 -m unittest discover -s tests/evidence -p 'test_*.py'`: 275 tests;
  274 passed, 0 skipped, one **pre-existing** expected preservation-gate
  failure, `test_no_unreviewed_content_changes`, from the Phase 1A/1B close-out
  state already on main. It is unrelated to this PR.
- `python3 tools/build.py` and `python3 tools/content_inventory.py` produced no
  changed generated site, catalogue, score, observation or inventory files.
  No production software scores, API contracts or MCP resources changed.

## Outstanding and limitations

- This PR does not merge or promote anything and starts from current main, so it
  does not include PR A's close-out changes. The two PRs can be reviewed
  independently.
- No production importer exists to migrate. If a future caller uses multiple
  repositories, it must adopt `merge_import_batch` and its scoped collection;
  there is no automatic migration of an existing flat persisted collection.
- The diagnostics shape change needs any future consumer to read
  `repository_id`, `metric` and `reason` rather than metric strings alone.
- No live Atlas fetch/import was run, by design.

## Lessons learned

- A metric name is not an identity; a failure must be checked before treating
  "no previous" as an invitation to record.

See the durable entries in
[`docs/lessons/atlas-repository-scope.md`](../lessons/atlas-repository-scope.md).

## Related records

- [Issue #162](https://github.com/mgifford/occ/issues/162)
- [Atlas import documentation](../software/evidence-exchange.md)
- [Atlas import schema](../../schemas/atlas-import.schema.json)
- [Atlas tests](../../tests/evidence/test_atlas.py)
- [Durable lessons](../lessons/atlas-repository-scope.md)
