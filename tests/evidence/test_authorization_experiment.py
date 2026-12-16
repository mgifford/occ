"""Tests for the bounded synthetic authorization-continuity experiment."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import authorization_experiment as experiment  # noqa: E402


class AuthorizationExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = experiment.run_experiment(write=False)
        cls.fixtures = json.loads((ROOT / 'demo' / 'authorization' / 'fixtures.json').read_text())

    def decisions(self):
        return {d['request_id']: d for d in self.report['decisions']}

    def test_synthetic_and_not_clinically_claimed(self):
        self.assertTrue(self.report['synthetic_only'])
        self.assertFalse(self.report['clinical_validation_claimed'])
        self.assertEqual(self.report['production_readiness'], 'not_assessed')
        self.assertTrue(all(d['synthetic_only'] for d in self.report['decisions']))

    def test_b_retrieves_authorized_history(self):
        d = self.decisions()['seq-1-b-retrieves-history']
        self.assertTrue(d['allowed'])
        self.assertEqual(d['decision'], 'permit')

    def test_formers_provider_is_denied_new_information(self):
        d = self.decisions()['seq-3-a-attempts-new-record']
        self.assertFalse(d['allowed'])
        self.assertIn('no-active-care-relationship', d['reasons'])
        self.assertIn('revoked-access-token', d['reasons'])

    def test_lawful_retention_does_not_become_future_access(self):
        d = self.decisions()['seq-4-a-retains-own-history']
        self.assertTrue(d['allowed'])
        # The same institution cannot read a record authored elsewhere.
        denied = self.decisions()['seq-3-a-attempts-new-record']
        self.assertFalse(denied['allowed'])

    def test_specialist_access_is_narrow_and_expires(self):
        allowed = self.decisions()['seq-5-c-specialist-access']
        expired = self.decisions()['seq-6-c-access-expired']
        self.assertTrue(allowed['allowed'])
        self.assertFalse(expired['allowed'])
        self.assertIn('expired-access-token', expired['reasons'])

    def test_all_required_negative_cases_pass(self):
        required = {
            'expired-authorization', 'revoked-authorization', 'incorrect-patient-identity',
            'unrelated-care-provider', 'excessively-broad-request', 'unauthorised-onward-disclosure',
            'stale-access-token', 'terminated-subscription', 'compromised-credentials',
            'unauthorised-delegation', 'conflicting-authorization-policies', 'unavailable-policy-service',
            'offline-sync-following-revocation', 'emergency-access-outside-conditions',
        }
        actual = {x['case_id'] for x in self.report['negative_case_results']}
        self.assertTrue(required.issubset(actual))
        self.assertTrue(self.report['summary']['negative_cases_all_passed'])
        self.assertTrue(all(x['passed'] for x in self.report['negative_case_results']))
        self.assertTrue(all(x['decision'] == 'deny' for x in self.report['negative_case_results']))

    def test_secondary_use_of_clinical_access_is_denied(self):
        results = {x['case_id']: x for x in self.report['negative_case_results']}
        secondary = results['secondary-use-not-authorized']
        self.assertTrue(secondary['passed'])
        self.assertIn('explicit-deny', secondary['reasons'])

    def test_patient_view_exposes_grants_and_history_without_credentials(self):
        view = self.report['patient_view']
        self.assertTrue(view['current_grants'])
        self.assertTrue(view['access_history'])
        serialized = json.dumps(view)
        for token in self.fixtures['tokens']:
            self.assertNotIn(token['id'], serialized)
        self.assertNotIn('token_id', serialized)
        self.assertTrue(any(g['retention_only'] for g in view['current_grants']))
        self.assertTrue(any(x['outcome'] == 'deny' for x in view['access_history']))

    def test_report_is_deterministic(self):
        second = experiment.run_experiment(write=False)
        self.assertEqual(self.report['summary'], second['summary'])
        self.assertEqual(self.report['decisions'], second['decisions'])
        self.assertEqual(self.report['negative_case_results'], second['negative_case_results'])

    def test_committed_evidence_matches_fresh_run(self):
        committed = json.loads((ROOT / 'demo' / 'authorization' / 'evidence' / 'authorization-report.json').read_text())
        self.assertEqual(committed['summary'], self.report['summary'])
        self.assertEqual(committed['decisions'], self.report['decisions'])
        self.assertEqual(committed['negative_case_results'], self.report['negative_case_results'])
        self.assertEqual(committed['fixture_file_sha256'], self.report['fixture_file_sha256'])

    def test_all_negative_case_reasons_are_reported(self):
        for result in self.report['negative_case_results']:
            self.assertIn(result['expected_reason'], result['reasons'], result['case_id'])

    def test_limitations_are_explicit(self):
        self.assertTrue(self.report['limitations'])
        self.assertTrue(self.report['not_demonstrated'])
        self.assertIn('Production readiness or scale', self.report['not_demonstrated'])


if __name__ == '__main__':
    unittest.main()
