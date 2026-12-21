"""Offline checks for the OCC-LHR-R001 test kit helpers and recorded report."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import lhr_assessment as kit  # noqa: E402


class LhrKitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol = kit.load_kit()
        cls.fixture = json.loads((ROOT / cls.protocol['initial_fixture']['path']).read_text())

    def test_protocol_hashes_match_the_fixture_and_template(self):
        self.assertTrue((ROOT / self.protocol['initial_fixture']['path']).exists())
        self.assertTrue((ROOT / self.protocol['template']['path']).exists())
        report = kit.dry_run()
        self.assertTrue(report['fixture_checks']['initial_fixture_sha256_matches'])
        self.assertTrue(report['fixture_checks']['ferroehr_fixture_sha256_matches'])
        self.assertTrue(report['fixture_checks']['template_sha256_matches'])
        self.assertEqual(report['report_type'], 'assessment-kit-plan')

    def test_correction_changes_one_value_without_mutating_the_input(self):
        flat_systolic = next(v for k, v in self.fixture.items() if k.endswith('/systolic|magnitude'))
        self.assertEqual(flat_systolic, self.protocol['correction']['from'])
        canonical = {
            'content': [{
                'name': {'value': 'Blood pressure'},
                'data': {'events': [{'data': {'items': [
                    {'name': {'value': 'Systolic'},
                     'value': {'magnitude': flat_systolic, 'units': 'mm[Hg]'}},
                    {'name': {'value': 'Diastolic'},
                     'value': {'magnitude': 76.0, 'units': 'mm[Hg]'}},
                ]}}]},
            }],
        }
        before = copy.deepcopy(canonical)
        corrected = kit.correct_composition(canonical, self.protocol)
        self.assertEqual(kit.quantity_magnitude(canonical, 'Systolic'), self.protocol['correction']['from'])
        self.assertEqual(kit.quantity_magnitude(corrected, 'Systolic'), self.protocol['correction']['to'])
        self.assertEqual(kit.quantity_magnitude(corrected, 'Diastolic'), 76.0)
        self.assertEqual(canonical, before)

    def test_a_missing_field_is_not_silently_ignored(self):
        with self.assertRaises(ValueError):
            kit.correct_composition({'content': []}, self.protocol)

    def test_composition_uid_reads_flat_canonical_and_etag_forms(self):
        self.assertEqual(kit.composition_uid(
            json.dumps({'uid': {'value': 'a::b::1'}}), {}), 'a::b::1')
        self.assertEqual(kit.composition_uid(
            json.dumps({'template/_uid': 'a::b::1'}), {}), 'a::b::1')
        self.assertEqual(kit.composition_uid(b'', {'ETag': '"a::b::1"'}), 'a::b::1')
        self.assertEqual(kit.uid_version('a::b::2'), 2)

    def test_recorded_ehrbase_run_is_a_complete_scoped_pass(self):
        report = json.loads(
            (ROOT / 'demo/lhr-assessment/evidence/ehrbase-run.json').read_text())
        self.assertEqual(report['kit_id'], 'occ-lhr-r001')
        self.assertEqual(report['report_type'], 'assessment-kit-run')
        self.assertEqual(report['software'], {
            'name': 'EHRbase', 'version': '2.39.0', 'base_url': 'http://127.0.0.1:8080'})
        self.assertTrue(report['passed'])
        self.assertEqual(report['status'], 'passed')
        self.assertTrue(report['checks'])
        self.assertTrue(all(c['result'] == 'pass' for c in report['checks']))
        self.assertEqual({c['id'] for c in report['checks']}, {
            'fixture_sha256', 'template_sha256', 'template_upload', 'ehr_create',
            'composition_create', 'read_back_content', 'provenance_and_audit_present',
            'correction_creates_new_version', 'prior_version_retrievable',
            'corrected_version_retrievable', 'audit_retained_on_both_versions',
        })
        self.assertTrue(any('not independent' in x for x in report['limitations']))

    def test_ferroehr_fixture_removes_only_the_unsupported_time_key(self):
        ferro = json.loads(
            (ROOT / self.protocol['ferroehr']['initial_fixture']['path']).read_text())
        removed = set(self.fixture) - set(ferro)
        self.assertEqual(removed, {'occ-anc-blood-pressure.v0.1.0/blood_pressure/time'})
        self.assertEqual({k: v for k, v in self.fixture.items() if k not in removed}, ferro)

    def test_recorded_ferroehr_run_is_a_complete_scoped_pass(self):
        report = json.loads(
            (ROOT / 'demo/lhr-assessment/evidence/ferroehr-run.json').read_text())
        self.assertEqual(report['kit_id'], 'occ-lhr-r001')
        self.assertEqual(report['adapter'], 'ferroehr')
        self.assertEqual(report['software']['name'], 'FerroEHR')
        self.assertEqual(report['software']['version'], '5.7.0')
        self.assertEqual(report['report_type'], 'assessment-kit-run')
        self.assertTrue(report['passed'])
        self.assertEqual(len(report['checks']), 11)
        self.assertTrue(all(c['result'] == 'pass' for c in report['checks']))
        self.assertEqual(report['fixture']['initial_fixture'],
                         self.protocol['ferroehr']['initial_fixture']['path'])


if __name__ == '__main__':
    unittest.main()
