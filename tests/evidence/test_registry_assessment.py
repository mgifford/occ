"""Offline checks for the OCC-REGISTRY-R001 OpenCR kit and recorded report."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import registry_assessment as kit  # noqa: E402


def load(path):
    return json.loads((ROOT / path).read_text())


class RegistryKitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol = load('demo/registry-assessment/protocol.json')
        cls.report = load('demo/registry-assessment/evidence/opencr-run.json')

    def test_all_five_fixture_hashes_match(self):
        dry = kit.dry_run()
        self.assertTrue(all(dry['fixture_checks'].values()))
        self.assertEqual(len(dry['fixture_checks']), 5)

    def test_fixture_pair_design_reaches_potential_and_auto_thresholds(self):
        def fixture(name):
            return load(self.protocol['fixtures'][name]['path'])
        a = fixture('potential_a')
        b = fixture('potential_b')
        c = fixture('auto_a')
        self.assertEqual(a['gender'], b['gender'])
        self.assertEqual(a['birthDate'], b['birthDate'])
        self.assertEqual(a['telecom'], b['telecom'])
        self.assertNotEqual(a['identifier'][0]['value'], b['identifier'][0]['value'])
        self.assertFalse(any(x['system'].endswith('artnumber') for x in a['identifier']))
        self.assertTrue(any(x['system'].endswith('artnumber') for x in c['identifier']))
        self.assertEqual(c['birthDate'], fixture('conflict')['birthDate'])

    def test_report_is_partial_from_one_audit_failure(self):
        self.assertEqual(self.report['status'], 'completed-with-findings')
        self.assertFalse(self.report['passed'])
        self.assertEqual(len(self.report['checks']), 42)
        failed = [c['id'] for c in self.report['checks'] if c['result'] == 'fail']
        self.assertEqual(failed, ['merge_resolution_writes_audit_event'])
        self.assertEqual(self.report['observations']['merge_audit_event_written'], False)

    def test_report_records_merge_without_audit_event_but_with_history(self):
        obs = self.report['observations']
        self.assertEqual(obs['audit_count_before_merge'], 2)
        self.assertEqual(obs['audit_count_after_merge'], 2)
        self.assertEqual(obs['new_audit_events_after_merge'], [])
        history_check = next(c for c in self.report['checks']
                             if c['id'] == 'merge_change_traceable_in_patient_history')
        self.assertEqual(history_check['result'], 'pass')
        self.assertEqual(obs['all_identifiers_unchanged'], True)
        self.assertTrue(any('no new AuditEvent' in x for x in self.report['limitations']))

    def test_report_records_distinct_match_outcomes_and_audit_details(self):
        obs = self.report['observations']
        self.assertEqual(obs['potential_match_rows'][0]['scores'], {'OCC-REG-A': 5})
        self.assertIn('potential_match_rows', obs)
        events = {a['action'] for a in obs['audit_events']}
        self.assertIn('C', events)
        self.assertIn('U', events)
        self.assertTrue(any(a['match_detail'] and 'occ-registry-e' in a['references'][-1]
                            for a in obs['audit_events']))
        self.assertTrue(any('unBreak' in a['entity_names'] for a in obs['audit_events']))
        self.assertIn('history_after_manual_break', obs)

    def test_protocol_pins_deployment_and_discloses_limits(self):
        self.assertEqual(self.protocol['matching']['auto_match_threshold'], 6)
        self.assertEqual(self.protocol['matching']['potential_match_threshold'], 4)
        self.assertIn('older than repository HEAD', self.protocol['source']['image_note'])
        self.assertTrue(self.protocol['source']['published_image'].startswith('intrahealth/opencr@sha256:'))
        self.assertTrue(any('AuditEvent' in x for x in self.protocol['limits']))


if __name__ == '__main__':
    unittest.main()
