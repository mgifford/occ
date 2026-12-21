"""Offline checks for the OCC-EXCHANGE-R001 HAPI FHIR kit and recorded run."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import exchange_assessment as kit  # noqa: E402


def load(path):
    return json.loads((ROOT / path).read_text())


class ExchangeKitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol = load('demo/exchange-assessment/protocol.json')
        cls.valid = load(cls.protocol['fixtures']['valid_bundle']['path'])
        cls.invalid = load(cls.protocol['fixtures']['invalid_bundle']['path'])
        cls.report = load('demo/exchange-assessment/evidence/hapi-run.json')

    def test_dry_run_hashes_match(self):
        report = kit.dry_run()
        self.assertTrue(report['fixture_checks']['profile_sha256_matches'])
        self.assertTrue(report['fixture_checks']['valid_bundle_sha256_matches'])
        self.assertTrue(report['fixture_checks']['invalid_bundle_sha256_matches'])
        self.assertEqual(report['report_type'], 'assessment-kit-plan')

    def test_valid_bundle_declares_profile_and_maps_bp_values(self):
        obs = kit._observation_resource(self.valid)
        self.assertEqual(obs['meta']['profile'],
                         ['http://hl7.org/fhir/StructureDefinition/bp'])
        self.assertEqual(kit._quantity(obs, '8480-6'), 118.0)
        self.assertEqual(kit._quantity(obs, '8462-4'), 76.0)
        self.assertEqual(obs['effectiveDateTime'], '2026-01-12T09:00:00Z')
        self.assertEqual(obs['subject']['reference'],
                         'urn:uuid:00000000-0000-4000-8000-000000000011')
        self.assertEqual(self.protocol['profile']['version'], '4.0.1')

    def test_invalid_bundle_differs_only_by_id_and_missing_effective_time(self):
        valid_obs = kit._observation_resource(self.valid)
        invalid_obs = kit._observation_resource(self.invalid)
        a = copy.deepcopy(valid_obs)
        b = copy.deepcopy(invalid_obs)
        self.assertIn('effectiveDateTime', a)
        self.assertNotIn('effectiveDateTime', b)
        a.pop('effectiveDateTime')
        self.assertEqual(a['id'], 'occ-exchange-bp-1')
        self.assertEqual(b['id'], 'occ-exchange-bp-invalid')
        a['id'] = b['id']
        self.assertEqual(a, b)

    def test_recorded_hapi_run_passes_all_fourteen_checks(self):
        self.assertEqual(self.report['status'], 'passed')
        self.assertTrue(self.report['passed'])
        self.assertEqual(len(self.report['checks']), 14)
        self.assertTrue(all(c['result'] == 'pass' for c in self.report['checks']))
        self.assertEqual(self.report['software']['version'], '9.0.0')
        self.assertEqual(self.report['server_metadata']['fhirVersion'], '4.0.1')

    def test_recorded_run_shows_validation_and_rejection_details(self):
        self.assertEqual(self.report['valid_validation']['severity_counts'], {'warning': 6})
        self.assertEqual(self.report['valid_transaction']['entry_statuses'],
                         ['201 Created', '201 Created'])
        self.assertEqual(self.report['invalid_validation']['severity_counts']['error'], 1)
        self.assertEqual(self.report['invalid_transaction']['http_status'], 422)
        self.assertTrue(self.report['invalid_path_observation']['path_reported'])
        self.assertTrue(self.report['invalid_path_observation']['bundle_expression_reported'])
        self.assertFalse(self.report['rejected_resources'][0]['persisted_after_rejection'])
        self.assertEqual(self.report['rejected_resources'][0]['http_status'], 422)
        self.assertTrue(all('CodeSystem is unknown' in x
                            for x in self.report['valid_validation']['warnings']))

    def test_mapping_limitations_and_raw_responses_are_recorded(self):
        self.assertEqual(len(self.report['mapping_limitations']), 5)
        self.assertIn('not a replacement for the authoritative longitudinal record',
                      ' '.join(self.report['mapping_limitations']))
        self.assertEqual(self.report['invalid_path_observation']['expected_path'],
                         'Observation.effective[x]')
        self.assertIn('invalid_bundle_validation', self.report['responses'])
        self.assertEqual(self.report['responses']['invalid_observation_read']['issue'][0]['severity'],
                         'error')


if __name__ == '__main__':
    unittest.main()
