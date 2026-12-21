"""Offline checks for the OCC-TERMINOLOGY-R002 Snowstorm kit and run."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(path):
    return json.loads((ROOT / path).read_text())


class TerminologyKitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol = load('demo/terminology-assessment/protocol.json')
        cls.report = load('demo/terminology-assessment/evidence/snowstorm-run.json')

    def test_report_passes_all_ten_checks(self):
        self.assertEqual(self.report['status'], 'passed')
        self.assertTrue(self.report['passed'])
        self.assertEqual(len(self.report['checks']), 10)
        self.assertTrue(all(c['result'] == 'pass' for c in self.report['checks']))
        self.assertEqual(self.report['software']['version'], '12.0.1')

    def test_known_lookup_retains_system_version_display_and_fsn(self):
        p = self.report['known_lookup_parameters']
        self.assertEqual(p['system'], 'http://snomed.info/sct')
        self.assertEqual(p['version'], 'http://snomed.info/sct/900000000000207008/version/20251219')
        self.assertEqual(p['display'], 'Clinical finding')
        fsn = [d['value'] for d in p['designation']
               if (d.get('use') or {}).get('code') == '900000000000003001']
        self.assertEqual(fsn, ['Clinical finding (finding)'])
        self.assertEqual(self.report['code_system']['title'], 'SNOMED CT release 2025-12-19')

    def test_unknown_code_is_explicit_not_found(self):
        issue = self.report['unknown_lookup_issue']
        self.assertEqual(issue['severity'], 'error')
        self.assertEqual(issue['code'], 'not-found')
        self.assertIn(self.protocol['lookup']['unknown_code'], issue['diagnostics'])
        self.assertEqual(self.report['responses']['unknown_lookup']['resourceType'], 'OperationOutcome')
        self.assertNotIn('parameter', self.report['responses']['unknown_lookup'])

    def test_fixture_and_limits_are_disclosed(self):
        self.assertEqual(self.protocol['fixture']['sha256'],
                         '4eff3f06f12233e82e7ed786fa1fdc34fa9c60c9fba1a358224351105e4878fe')
        self.assertIn('Affiliate License', self.protocol['fixture']['licence_note'])
        self.assertTrue(any('microtest subset' in x for x in self.protocol['limits']))
        self.assertTrue(any('20250301' in x for x in self.protocol['limits']))


if __name__ == '__main__':
    unittest.main()
