import unittest

from tools.evidence.atlas import merge_import, validate_payload


def payload(observed_at='2026-12-08', state='measured', repository_id='github:apache/kafka'):
    return {
        'schema_version': '1.0',
        'source': 'dpi-ecosystem-atlas',
        'methodology': 'atlas-community-health-0.1',
        'observations': [{
            'repository_id': repository_id,
            'metric': 'commits_12m',
            'value': 2157,
            'state': state,
            'observed_at': observed_at,
            'source_url': 'https://api.github.com/repos/apache/kafka/stats/participation',
            'method': 'GitHub participation statistics',
        }],
    }


class AtlasImportTests(unittest.TestCase):
    def test_valid_payload(self):
        self.assertEqual(validate_payload(payload()), [])

    def test_missing_fields_are_rejected(self):
        errors = validate_payload({'schema_version': '1.0', 'source': 'x'})
        self.assertTrue(any('observations' in error for error in errors))

    def test_invalid_state_and_identity_are_rejected(self):
        data = payload(state='confident')
        data['observations'][0]['repository_id'] = 'kafka'
        errors = validate_payload(data)
        self.assertTrue(any('state' in error for error in errors))
        self.assertTrue(any('canonical forge id' in error for error in errors))

    def test_newer_measurement_is_accepted_with_provenance(self):
        local = {'commits_12m': {
            'repository_id': 'github:apache/kafka', 'metric': 'commits_12m',
            'value': 2000, 'state': 'measured', 'observed_at': '2026-12-01',
        }}
        merged, diagnostics = merge_import(local, payload(), imported_at='2026-12-09')
        self.assertEqual(merged['commits_12m']['value'], 2157)
        self.assertEqual(merged['commits_12m']['imported_from']['source'], 'dpi-ecosystem-atlas')
        self.assertIn('commits_12m', diagnostics['accepted'])

    def test_older_measurement_is_not_accepted(self):
        local = {'commits_12m': {
            'repository_id': 'github:apache/kafka', 'metric': 'commits_12m',
            'value': 2200, 'state': 'measured', 'observed_at': '2026-12-10',
        }}
        merged, diagnostics = merge_import(local, payload('2026-12-01'))
        self.assertEqual(merged['commits_12m']['value'], 2200)
        self.assertEqual(diagnostics['rejected'][0]['reason'], 'local observation is newer or equal')

    def test_failed_import_never_replaces_a_measurement(self):
        local = {'commits_12m': {
            'repository_id': 'github:apache/kafka', 'metric': 'commits_12m',
            'value': 2200, 'state': 'measured', 'observed_at': '2026-12-01',
        }}
        merged, diagnostics = merge_import(local, payload('2026-12-08', state='rate-limited'))
        self.assertEqual(merged['commits_12m']['value'], 2200)
        self.assertIn('import state', diagnostics['rejected'][0]['reason'])

    def test_import_can_fill_an_absent_or_failed_metric(self):
        local = {'commits_12m': {'state': 'rate-limited', 'repository_id': 'github:apache/kafka'}}
        merged, diagnostics = merge_import(local, payload('2026-12-08'))
        self.assertEqual(merged['commits_12m']['value'], 2157)
        self.assertIn('commits_12m', diagnostics['accepted'])

    def test_identity_change_is_rejected(self):
        local = {'commits_12m': {
            'repository_id': 'github:apache/kafka', 'metric': 'commits_12m',
            'value': 2200, 'state': 'measured', 'observed_at': '2026-12-01',
        }}
        merged, diagnostics = merge_import(local, payload('2026-12-08', repository_id='github:other/repo'))
        self.assertEqual(merged['commits_12m']['repository_id'], 'github:apache/kafka')
        self.assertIn('identity', diagnostics['rejected'][0]['reason'])

    def test_invalid_payload_raises(self):
        with self.assertRaises(ValueError):
            merge_import({}, {'schema_version': '1.0'})


if __name__ == '__main__':
    unittest.main()
