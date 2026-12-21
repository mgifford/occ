import copy
import unittest

from tools.evidence.atlas import merge_import, merge_import_batch, validate_payload

REPO_A = 'github:example/alpha'
REPO_B = 'gitlab:example/beta'
METRIC = 'commits_12m'


def observation(repository_id=REPO_A, value=42, observed_at='2026-12-08',
                state='measured', metric=METRIC):
    url_slug = str(repository_id).replace(':', '/')
    return {
        'repository_id': repository_id,
        'metric': metric,
        'value': value,
        'state': state,
        'observed_at': observed_at,
        'source_url': f'https://fixtures.example/{url_slug}/stats',
        'method': 'synthetic fixture collector 1.0',
    }


def payload(*observations, source='synthetic-atlas', methodology='synthetic-method-1.0'):
    return {
        'schema_version': '1.0',
        'source': source,
        'methodology': methodology,
        'observations': list(observations),
    }


def local(value=100, observed_at='2026-12-01', repository_id=REPO_A):
    return {
        'repository_id': repository_id,
        'metric': METRIC,
        'value': value,
        'state': 'measured',
        'observed_at': observed_at,
    }


def accepted_keys(diagnostics):
    return {(item['repository_id'], item['metric']) for item in diagnostics['accepted']}


class AtlasImportValidationTests(unittest.TestCase):
    def test_valid_payload(self):
        self.assertEqual(validate_payload(payload(observation())), [])

    def test_schema_version_and_required_fields_are_checked(self):
        self.assertTrue(validate_payload({'schema_version': '1.0', 'source': 'x'}))
        self.assertTrue(validate_payload({'schema_version': '2.0', 'source': 'x', 'observations': [observation()]}))
        self.assertIn('source must be a non-empty string', validate_payload(payload(observation(), source='')))
        self.assertEqual(validate_payload(payload()), ['observations must not be empty'])

    def test_invalid_state_and_repository_identity_are_rejected(self):
        data = payload(observation(state='confident', repository_id='not-a-forge'))
        errors = validate_payload(data)
        self.assertTrue(any('state is invalid' in error for error in errors))
        self.assertTrue(any('canonical forge id' in error for error in errors))

    def test_invalid_repository_identities(self):
        for invalid in ['github:', 'github:onlyowner', 'github:/repo', 'gitlab:group//repo',
                        'codeberg:example/repo', 42, None, ' github:example/repo']:
            with self.subTest(repository_id=invalid):
                self.assertTrue(any(
                    'canonical forge id' in error
                    for error in validate_payload(payload(observation(repository_id=invalid)))
                ))

    def test_gitlab_nested_group_identity_is_valid(self):
        self.assertEqual(validate_payload(payload(observation(repository_id='gitlab:group/subgroup/project'))), [])

    def test_malformed_observation_shapes_do_not_crash_validation(self):
        for malformed in [None, 'not an object', {'repository_id': REPO_A}]:
            with self.subTest(observation=malformed):
                errors = validate_payload(payload(malformed))
                self.assertTrue(any(error.startswith('observations[0]') for error in errors))
        data = payload(observation())
        data['observations'][0]['state'] = ['measured']
        data['observations'][0]['metric'] = ['commits_12m']
        errors = validate_payload(data)
        self.assertTrue(any('state is invalid' in error for error in errors))
        self.assertTrue(any('metric is invalid' in error for error in errors))

    def test_invalid_payload_raises_from_both_entry_points(self):
        with self.assertRaises(ValueError):
            merge_import({}, {'schema_version': '1.0'})
        with self.assertRaises(ValueError):
            merge_import_batch({}, {'schema_version': '1.0'})


class AtlasSingleRepositoryTests(unittest.TestCase):
    def test_newer_measurement_is_accepted_with_provenance(self):
        merged, diagnostics = merge_import(
            {METRIC: local()},
            payload(observation(value=2157, observed_at='2026-12-08'), methodology='fixture-method-2.0'),
            imported_at='2026-12-09',
        )
        item = merged[METRIC]
        self.assertEqual(item['value'], 2157)
        self.assertEqual(item['observed_at'], '2026-12-08')
        self.assertEqual(item['source_url'], 'https://fixtures.example/github/example/alpha/stats')
        self.assertEqual(item['method'], 'synthetic fixture collector 1.0')
        self.assertEqual(item['imported_from'], {
            'source': 'synthetic-atlas',
            'methodology': 'fixture-method-2.0',
            'imported_at': '2026-12-09',
        })
        self.assertEqual(accepted_keys(diagnostics), {(REPO_A, METRIC)})

    def test_older_measurement_is_not_accepted(self):
        merged, diagnostics = merge_import(
            {METRIC: local(value=2200, observed_at='2026-12-10')},
            payload(observation(observed_at='2026-12-01')),
        )
        self.assertEqual(merged[METRIC]['value'], 2200)
        self.assertEqual(diagnostics['rejected'][0]['reason'], 'local observation is newer or equal')
        self.assertEqual(diagnostics['rejected'][0]['repository_id'], REPO_A)
        self.assertEqual(diagnostics['rejected'][0]['metric'], METRIC)

    def test_equal_observation_is_not_accepted(self):
        merged, diagnostics = merge_import(
            {METRIC: local(value=2200, observed_at='2026-12-08')},
            payload(observation(value=9999, observed_at='2026-12-08')),
        )
        self.assertEqual(merged[METRIC]['value'], 2200)
        self.assertEqual(diagnostics['accepted'], [])
        self.assertEqual(diagnostics['rejected'][0]['reason'], 'local observation is newer or equal')

    def test_failed_import_never_replaces_a_measurement(self):
        merged, diagnostics = merge_import(
            {METRIC: local(value=2200, observed_at='2026-12-01')},
            payload(observation(observed_at='2026-12-08', state='rate-limited')),
        )
        self.assertEqual(merged[METRIC]['value'], 2200)
        self.assertEqual(merged[METRIC]['state'], 'measured')
        rejected = diagnostics['rejected'][0]
        self.assertEqual(rejected['repository_id'], REPO_A)
        self.assertEqual(rejected['metric'], METRIC)
        self.assertEqual(rejected['state'], 'rate-limited')
        self.assertIn('import state', rejected['reason'])

    def test_failed_first_observation_is_rejected(self):
        merged, diagnostics = merge_import(
            {},
            payload(observation(state='rate-limited', observed_at='2026-12-08')),
        )
        self.assertEqual(merged, {})
        self.assertEqual(diagnostics['accepted'], [])
        self.assertEqual(len(diagnostics['rejected']), 1)
        self.assertEqual(diagnostics['rejected'][0]['repository_id'], REPO_A)
        self.assertEqual(diagnostics['rejected'][0]['metric'], METRIC)
        self.assertEqual(diagnostics['rejected'][0]['state'], 'rate-limited')

    def test_import_can_fill_an_absent_or_failed_metric(self):
        failed = {'repository_id': REPO_A, 'metric': METRIC, 'state': 'rate-limited'}
        merged, diagnostics = merge_import({METRIC: failed}, payload(observation(value=2157)))
        self.assertEqual(merged[METRIC]['value'], 2157)
        self.assertEqual(accepted_keys(diagnostics), {(REPO_A, METRIC)})

    def test_identity_change_is_rejected(self):
        merged, diagnostics = merge_import(
            {METRIC: local(value=2200)},
            payload(observation(repository_id=REPO_B, observed_at='2026-12-08')),
        )
        self.assertEqual(merged[METRIC]['repository_id'], REPO_A)
        self.assertEqual(diagnostics['rejected'][0]['repository_id'], REPO_B)
        self.assertEqual(diagnostics['rejected'][0]['metric'], METRIC)
        self.assertIn('identity', diagnostics['rejected'][0]['reason'])

    def test_multi_repository_payload_is_rejected_by_single_repository_entry_point(self):
        with self.assertRaisesRegex(ValueError, 'merge_import_batch'):
            merge_import({}, payload(
                observation(repository_id=REPO_A, value=1),
                observation(repository_id=REPO_B, value=2),
            ))

    def test_single_repository_collection_is_not_modified(self):
        before = {METRIC: local()}
        snapshot = copy.deepcopy(before)
        merge_import(before, payload(observation(value=2157)))
        self.assertEqual(before, snapshot)


class AtlasBatchImportTests(unittest.TestCase):
    def test_two_repositories_with_same_metric_remain_distinct(self):
        merged, diagnostics = merge_import_batch({}, payload(
            observation(repository_id=REPO_A, value=101, observed_at='2026-12-08'),
            observation(repository_id=REPO_B, value=202, observed_at='2026-12-07'),
        ), imported_at='2026-12-09')

        self.assertEqual(set(merged), {REPO_A, REPO_B})
        self.assertEqual(merged[REPO_A][METRIC]['value'], 101)
        self.assertEqual(merged[REPO_B][METRIC]['value'], 202)
        self.assertEqual(merged[REPO_A][METRIC]['observed_at'], '2026-12-08')
        self.assertEqual(merged[REPO_B][METRIC]['observed_at'], '2026-12-07')
        self.assertEqual(merged[REPO_A][METRIC]['imported_from']['imported_at'], '2026-12-09')
        self.assertEqual(merged[REPO_B][METRIC]['imported_from']['source'], 'synthetic-atlas')
        self.assertEqual(accepted_keys(diagnostics), {(REPO_A, METRIC), (REPO_B, METRIC)})
        self.assertEqual(set(diagnostics['repositories']), {REPO_A, REPO_B})

    def test_batch_fills_multiple_repositories_into_scoped_collection(self):
        local_state = {REPO_A: {METRIC: local(value=100, observed_at='2026-12-01')}}
        merged, diagnostics = merge_import_batch(local_state, payload(
            observation(repository_id=REPO_A, value=150, observed_at='2026-12-08'),
            observation(repository_id=REPO_B, value=250, observed_at='2026-12-08'),
        ))
        self.assertEqual(merged[REPO_A][METRIC]['value'], 150)
        self.assertEqual(merged[REPO_B][METRIC]['value'], 250)
        self.assertEqual(set(merged), {REPO_A, REPO_B})
        self.assertEqual(accepted_keys(diagnostics), {(REPO_A, METRIC), (REPO_B, METRIC)})

    def test_newer_batch_observation_replaces_older_for_same_repository(self):
        local_state = {REPO_A: {METRIC: local(value=100, observed_at='2026-12-01')}}
        merged, diagnostics = merge_import_batch(
            local_state, payload(observation(value=150, observed_at='2026-12-08')),
        )
        self.assertEqual(merged[REPO_A][METRIC]['value'], 150)
        self.assertEqual(merged[REPO_A][METRIC]['imported_from']['methodology'], 'synthetic-method-1.0')
        self.assertEqual(accepted_keys(diagnostics), {(REPO_A, METRIC)})

    def test_older_or_equal_batch_observation_is_not_accepted(self):
        for observed_at in ['2026-12-01', '2026-12-08']:
            with self.subTest(observed_at=observed_at):
                local_state = {REPO_A: {METRIC: local(value=2200, observed_at='2026-12-08')}}
                merged, diagnostics = merge_import_batch(
                    local_state, payload(observation(value=9999, observed_at=observed_at)),
                )
                self.assertEqual(merged[REPO_A][METRIC]['value'], 2200)
                self.assertEqual(diagnostics['accepted'], [])
                self.assertIn('newer or equal', diagnostics['rejected'][0]['reason'])

    def test_failed_batch_refresh_preserves_last_valid_measurement(self):
        local_state = {REPO_A: {METRIC: local(value=2200, observed_at='2026-12-01')}}
        merged, diagnostics = merge_import_batch(
            local_state, payload(observation(state='timeout', observed_at='2026-12-08')),
        )
        self.assertEqual(merged[REPO_A][METRIC]['value'], 2200)
        self.assertEqual(merged[REPO_A][METRIC]['state'], 'measured')
        self.assertEqual(diagnostics['accepted'], [])
        self.assertEqual(diagnostics['rejected'][0]['repository_id'], REPO_A)
        self.assertEqual(diagnostics['rejected'][0]['state'], 'timeout')

    def test_failed_first_observation_is_rejected_in_batch(self):
        merged, diagnostics = merge_import_batch(
            {}, payload(observation(state='permission-denied', observed_at='2026-12-08')),
        )
        self.assertEqual(merged, {})
        self.assertEqual(diagnostics['accepted'], [])
        self.assertEqual(diagnostics['rejected'][0]['repository_id'], REPO_A)
        self.assertEqual(diagnostics['rejected'][0]['metric'], METRIC)
        self.assertEqual(diagnostics['rejected'][0]['state'], 'permission-denied')

    def test_failure_for_one_repository_does_not_affect_another(self):
        local_state = {
            REPO_A: {METRIC: local(value=111, observed_at='2026-12-01')},
            REPO_B: {METRIC: local(value=222, observed_at='2026-12-01', repository_id=REPO_B)},
        }
        merged, diagnostics = merge_import_batch(local_state, payload(
            observation(repository_id=REPO_A, value=999, observed_at='2026-12-09', state='collection-error'),
            observation(repository_id=REPO_B, value=333, observed_at='2026-12-09'),
        ))
        self.assertEqual(merged[REPO_A][METRIC]['value'], 111)
        self.assertEqual(merged[REPO_A][METRIC]['state'], 'measured')
        self.assertEqual(merged[REPO_B][METRIC]['value'], 333)
        self.assertEqual(diagnostics['rejected'][0]['repository_id'], REPO_A)
        self.assertEqual(diagnostics['accepted'], [{'repository_id': REPO_B, 'metric': METRIC}])

    def test_different_repository_with_same_metric_is_not_a_collision(self):
        local_state = {REPO_A: {METRIC: local(value=111, observed_at='2026-12-01')}}
        merged, diagnostics = merge_import_batch(local_state, payload(
            observation(repository_id=REPO_B, value=222, observed_at='2026-12-02'),
        ))
        self.assertEqual(merged[REPO_A][METRIC]['value'], 111)
        self.assertEqual(merged[REPO_B][METRIC]['value'], 222)
        self.assertEqual(accepted_keys(diagnostics), {(REPO_B, METRIC)})

    def test_source_methodology_date_and_import_provenance_are_retained(self):
        merged, _ = merge_import_batch({}, payload(
            observation(value=77, observed_at='2026-12-08'),
            source='synthetic-atlas-source',
            methodology='synthetic-method-9',
        ), imported_at='2026-12-20')
        item = merged[REPO_A][METRIC]
        self.assertEqual(item['source_url'], 'https://fixtures.example/github/example/alpha/stats')
        self.assertEqual(item['method'], 'synthetic fixture collector 1.0')
        self.assertEqual(item['observed_at'], '2026-12-08')
        self.assertEqual(item['imported_from'], {
            'source': 'synthetic-atlas-source',
            'methodology': 'synthetic-method-9',
            'imported_at': '2026-12-20',
        })

    def test_batch_input_collections_are_not_modified(self):
        local_state = {
            REPO_A: {METRIC: local(value=111)},
            REPO_B: {METRIC: local(value=222, repository_id=REPO_B)},
        }
        local_snapshot = copy.deepcopy(local_state)
        incoming = payload(
            observation(repository_id=REPO_A, value=333, observed_at='2026-12-08'),
            observation(repository_id=REPO_B, value=444, observed_at='2026-12-08'),
        )
        incoming_snapshot = copy.deepcopy(incoming)
        merge_import_batch(local_state, incoming)
        self.assertEqual(local_state, local_snapshot)
        self.assertEqual(incoming, incoming_snapshot)

    def test_batch_rejects_misscoped_or_malformed_local_collection(self):
        with self.assertRaisesRegex(ValueError, 'repository-scoped observations'):
            merge_import_batch([], payload(observation()))
        with self.assertRaisesRegex(ValueError, 'repository-scoped observations'):
            merge_import_batch({'not-a-forge': {}}, payload(observation()))
        with self.assertRaisesRegex(ValueError, 'repository-scoped observations'):
            merge_import_batch({REPO_A: []}, payload(observation()))
        with self.assertRaisesRegex(ValueError, 'repository-scoped observations'):
            merge_import_batch(
                {REPO_A: {METRIC: local(repository_id=REPO_B)}},
                payload(observation(repository_id=REPO_A, value=333)),
            )

    def test_single_repository_batch_keeps_legacy_flat_result_before_scoping(self):
        merged, diagnostics = merge_import_batch({}, payload(observation(value=12)))
        self.assertEqual(merged, {REPO_A: {METRIC: merged[REPO_A][METRIC]}})
        self.assertEqual(merged[REPO_A][METRIC]['value'], 12)
        self.assertEqual(accepted_keys(diagnostics), {(REPO_A, METRIC)})


if __name__ == '__main__':
    unittest.main()
