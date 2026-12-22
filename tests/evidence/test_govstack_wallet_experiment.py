"""Offline tests for the synthetic Wallet immunization decision simulation."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import govstack_wallet_experiment as experiment  # noqa: E402


class GovStackWalletExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixtures = json.loads((ROOT / 'demo/govstack-wallet/fixtures.json').read_text())
        cls.report = experiment.run_experiment(write=False)
        cls.by_id = {case['case_id']: case for case in cls.report['cases']}

    def test_report_makes_only_synthetic_claims(self):
        self.assertTrue(self.report['synthetic_only'])
        self.assertFalse(self.report['clinical_validation_claimed'])
        self.assertFalse(self.report['wallet_validation_claimed'])
        self.assertFalse(self.report['accessibility_validation_claimed'])
        self.assertFalse(self.report['trust_network_validation_claimed'])
        self.assertEqual(self.report['production_readiness'], 'not_assessed')
        self.assertFalse(self.report['summary'].get('wallet_validation_claimed', False))

    def test_all_cases_match_their_expectations(self):
        self.assertEqual(self.report['summary']['cases'], 16)
        self.assertEqual(self.report['summary']['passed'], 16)
        self.assertTrue(all(x['matches_expected'] for x in self.report['cases']))
        self.assertTrue(self.report['summary']['extra_field_control_rejected'])

    def test_every_case_links_to_valid_journey_mapping_or_gap(self):
        journeys = {j['id']: {s['stage'] for s in j.get('stages', [])}
                    for j in json.loads((ROOT / 'data/journeys.json').read_text())['items']}
        mapping_ids = {x['id'] for x in json.loads((ROOT / 'data/govstack-mappings.json').read_text())['items']}
        gap_ids = {x['id'] for x in json.loads((ROOT / 'data/gaps.json').read_text())['items']}
        for case in self.fixtures['cases']:
            self.assertTrue(case['journey_refs'], case['id'])
            for ref in case['journey_refs']:
                self.assertIn(ref['journey_id'], journeys, case['id'])
                self.assertIn(ref['stage'], journeys[ref['journey_id']], case['id'])
            self.assertTrue(case['mapping_refs'] or case['gap_refs'], case['id'])
            self.assertTrue(set(case['mapping_refs']) <= mapping_ids, case['id'])
            self.assertTrue(set(case['gap_refs']) <= gap_ids, case['id'])
            self.assertTrue(case['expected_result'].strip(), case['id'])
        for outcome in self.report['cases']:
            self.assertTrue(outcome['evidence_ref'].startswith('demo/govstack-wallet/fixtures.json#'))
            self.assertEqual(outcome['expected_result'], outcome['expected_result'].strip())
            self.assertIn('observation', outcome)

    def test_every_case_defines_the_required_inputs(self):
        required = {'subject_id', 'actor_id', 'actor_role', 'authority_period', 'purpose',
                    'requested_claims', 'issuer_id', 'issuer_trust', 'credential', 'status_check',
                    'connection', 'channel', 'desired_resource'}
        for case in self.fixtures['cases']:
            self.assertTrue(required <= set(case['input']), case['id'])
            authority = case['input']['authority_period']
            self.assertTrue({'actor_id', 'subject_id', 'starts_at', 'ends_at', 'purposes', 'claims'} <= set(authority), case['id'])
            credential = case['input']['credential']
            self.assertTrue({'id', 'subject_id', 'issuer_id', 'issued_at', 'expires_at'} <= set(credential), case['id'])
            self.assertTrue({'result', 'checked_at', 'source'} <= set(case['input']['status_check']), case['id'])

    def test_freshness_boundary_is_inclusive_and_stale_becomes_unknown(self):
        ages = {}
        for cid in ('WALLET-CASE-006', 'WALLET-CASE-007', 'WALLET-CASE-008'):
            observation = self.by_id[cid]['observation']
            ages[cid] = observation['status_age_seconds']
            self.assertEqual(observation['freshness_limit_seconds'], 3600)
        self.assertEqual(ages, {'WALLET-CASE-006': 3599,
                                'WALLET-CASE-007': 3600,
                                'WALLET-CASE-008': 3601})
        self.assertEqual(self.by_id['WALLET-CASE-006']['observation']['decision'], 'permit-minimum-disclosure')
        self.assertEqual(self.by_id['WALLET-CASE-007']['observation']['decision'], 'permit-minimum-disclosure')
        stale = self.by_id['WALLET-CASE-008']['observation']
        self.assertEqual(stale['decision'], 'unknown')
        self.assertEqual(stale['verification'], 'unknown')
        self.assertEqual(stale['fields_actually_disclosed'], [])
        self.assertIn('stale-cached-status', stale['reasons'])

    def test_unknown_result_is_never_an_automatic_exclusion(self):
        unknown = [c for c in self.report['cases'] if c['observation']['verification'] == 'unknown']
        self.assertEqual(len(unknown), 3)
        for case in unknown:
            self.assertEqual(case['observation']['fields_actually_disclosed'], [])
            self.assertIn('assisted', case['observation']['fallback'].lower())
            self.assertIn('not an exclusion from care or school', case['observation']['fallback'])

    def test_denied_and_unknown_cases_disclose_no_fields(self):
        for case in self.report['cases']:
            if case['observation']['verification'] != 'positive':
                self.assertEqual(case['observation']['fields_actually_disclosed'], [], case['case_id'])
                self.assertFalse(case['observation']['fields_actually_disclosed'])

    def test_deliberate_extra_field_fails_the_comparison(self):
        case = self.fixtures['cases'][0]
        broken = copy.deepcopy(self.report['cases'][0]['observation'])
        broken['fields_actually_disclosed'] = ['vaccination_status', 'batch_lot']
        errors = experiment.compare_expected(case, broken)
        self.assertTrue(any('extra field disclosed: batch_lot' in e for e in errors), errors)
        self.assertTrue(self.report['controls'][0]['rejected'])

    def test_evaluator_does_not_echo_the_expected_result(self):
        case = copy.deepcopy(self.fixtures['cases'][0])
        original = experiment.evaluate(case['input'], {
            'fixed_clock': self.fixtures['fixed_clock'],
            'freshness_interval_seconds': self.fixtures['freshness_rule']['freshness_interval_seconds'],
            'synthetic_identifiers': self.fixtures['synthetic_identifiers'],
        })
        case['expected'] = {'decision': 'deny', 'verification': 'not-positive',
                            'fields_actually_disclosed': [], 'reasons_include': ['nope']}
        again = experiment.evaluate(case['input'], {
            'fixed_clock': self.fixtures['fixed_clock'],
            'freshness_interval_seconds': self.fixtures['freshness_rule']['freshness_interval_seconds'],
            'synthetic_identifiers': self.fixtures['synthetic_identifiers'],
        })
        self.assertEqual(original, again)
        self.assertTrue(experiment.compare_expected(case, again))
        no_expected = copy.deepcopy(self.fixtures['cases'][0])
        no_expected.pop('expected')
        self.assertEqual(original, experiment.evaluate(no_expected['input'], {
            'fixed_clock': self.fixtures['fixed_clock'],
            'freshness_interval_seconds': self.fixtures['freshness_rule']['freshness_interval_seconds'],
            'synthetic_identifiers': self.fixtures['synthetic_identifiers'],
        }))

    def test_changing_an_input_changes_the_decision(self):
        case = copy.deepcopy(self.fixtures['cases'][0])
        baseline = experiment.evaluate(case['input'], {
            'fixed_clock': self.fixtures['fixed_clock'],
            'freshness_interval_seconds': self.fixtures['freshness_rule']['freshness_interval_seconds'],
            'synthetic_identifiers': self.fixtures['synthetic_identifiers'],
        })
        case['input']['status_check']['result'] = 'revoked'
        changed = experiment.evaluate(case['input'], {
            'fixed_clock': self.fixtures['fixed_clock'],
            'freshness_interval_seconds': self.fixtures['freshness_rule']['freshness_interval_seconds'],
            'synthetic_identifiers': self.fixtures['synthetic_identifiers'],
        })
        self.assertNotEqual(baseline['decision'], changed['decision'])
        self.assertIn('credential-revoked', changed['reasons'])

    def test_report_never_logs_a_full_clinical_history(self):
        sentinel = self.fixtures['redaction_control']['clinical_history_sentinel']
        self.assertNotIn(sentinel, json.dumps(self.report))
        self.assertNotIn('full_history', json.dumps(self.report))
        for outcome in self.report['cases']:
            self.assertTrue(set(outcome['observation']['fields_actually_disclosed']) <= {'vaccination_status'})

    def test_shared_synthetic_identifiers_are_present(self):
        ids = self.fixtures['synthetic_identifiers']
        for key in ('subject_id', 'credential_id', 'certificate_id',
                    'issued_document_version_id', 'clinical_record_id', 'grant_id'):
            self.assertTrue(ids[key].startswith('synthetic-'), key)
        self.assertEqual(ids['subject_id'], 'synthetic-child-001')
        self.assertEqual(ids['credential_id'], 'synthetic-immunization-credential-001')

    def test_human_manual_scripts_exist_and_are_not_claimed_run(self):
        text = (ROOT / 'docs/profiles/wallet-manual-checks.md').read_text()
        lower = text.lower()
        for term in ('keyboard', 'screen reader', 'understandable disclosure', 'language change', 'assisted'):
            self.assertIn(term, lower)
        self.assertIn('not run', lower)
        self.assertIn('not executed', lower)

    def test_committed_evidence_and_markdown_match_a_fresh_run(self):
        committed = json.loads((ROOT / 'demo/govstack-wallet/evidence/wallet-decision-report.json').read_text())
        self.assertEqual(committed, self.report)
        self.assertEqual((ROOT / 'demo/govstack-wallet/evidence/wallet-decision-report.md').read_text(),
                         experiment.render_markdown(self.report))
        self.assertEqual(experiment.run_experiment(write=False), self.report)


if __name__ == '__main__':
    unittest.main()
