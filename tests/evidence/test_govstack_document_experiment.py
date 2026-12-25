"""Offline tests for the synthetic Document Management certificate experiment."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import govstack_document_experiment as experiment  # noqa: E402
import govstack_wallet_experiment as wallet_experiment  # noqa: E402


class GovStackDocumentExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixtures = json.loads((ROOT / 'demo/govstack-document-management/fixtures.json').read_text())
        cls.wallet = json.loads((ROOT / 'demo/govstack-wallet/fixtures.json').read_text())
        cls.report = experiment.run_experiment(write=False)
        cls.by_id = {x['action_id']: x for x in cls.report['cases']}

    def test_report_makes_only_synthetic_claims(self):
        self.assertTrue(self.report['synthetic_only'])
        for key in ('clinical_validation_claimed', 'wallet_validation_claimed',
                    'document_management_validation_claimed', 'accessibility_validation_claimed',
                    'trust_network_validation_claimed'):
            self.assertFalse(self.report[key], key)
        self.assertEqual(self.report['production_readiness'], 'not_assessed')
        self.assertTrue(self.report['summary']['consistent'])
        self.assertEqual(self.report['summary']['consistency_errors'], [])
        self.assertEqual(self.report['summary']['passed'], 18)
        self.assertEqual(len(self.report['cases']), 18)

    def test_every_action_links_to_journey_mapping_or_gap(self):
        journeys = {j['id']: {s['stage'] for s in j.get('stages', [])}
                    for j in json.loads((ROOT / 'data/journeys.json').read_text())['items']}
        mapping_ids = {x['id'] for x in json.loads((ROOT / 'data/govstack-mappings.json').read_text())['items']}
        gap_ids = {x['id'] for x in json.loads((ROOT / 'data/gaps.json').read_text())['items']}
        for action in self.fixtures['actions']:
            self.assertTrue(action['journey_refs'], action['id'])
            for ref in action['journey_refs']:
                self.assertIn(ref['journey_id'], journeys, action['id'])
                self.assertIn(ref['stage'], journeys[ref['journey_id']], action['id'])
            self.assertTrue(set(action['mapping_refs']) <= mapping_ids, action['id'])
            self.assertTrue(set(action['gap_refs']) <= gap_ids, action['id'])
            self.assertTrue(action['mapping_refs'] or action['gap_refs'], action['id'])
            self.assertTrue(action['expected_result'].strip(), action['id'])

    def test_status_check_returns_no_content(self):
        for action_id in ('DOC-ACTION-001', 'DOC-ACTION-010'):
            observation = self.by_id[action_id]['observation']
            self.assertEqual(observation['decision'], 'status-only')
            self.assertFalse(observation['content_returned'])
            self.assertEqual(observation['fields_returned'], ['issuance_status'])
            self.assertEqual(observation['status_returned'], 'valid')
        self.assertEqual(self.by_id['DOC-ACTION-010']['observation']['decision'],
                         self.by_id['DOC-ACTION-001']['observation']['decision'])

    def test_claim_check_alone_does_not_authorize_document_read(self):
        outcome = self.by_id['DOC-ACTION-003']
        self.assertEqual(outcome['observation']['decision'], 'deny')
        self.assertIn('no-matching-grant', outcome['observation']['reasons'])
        self.assertFalse(outcome['observation']['content_returned'])
        # The referenced phase 2 claim check is genuinely positive.
        wallet_cases = {c['id']: c for c in self.wallet['cases']}
        policy = {
            'fixed_clock': self.wallet['fixed_clock'],
            'freshness_interval_seconds': self.wallet['freshness_rule']['freshness_interval_seconds'],
            'synthetic_identifiers': self.wallet['synthetic_identifiers'],
        }
        observed = wallet_experiment.evaluate(wallet_cases['WALLET-CASE-001']['input'], policy)
        self.assertEqual(observed['decision'], 'permit-minimum-disclosure')
        helpers = {a['claim_check_ref'] for a in self.fixtures['actions'] if a.get('claim_check_ref')}
        self.assertTrue(helpers <= set(wallet_cases))
        for ref in helpers:
            self.assertEqual(wallet_experiment.evaluate(wallet_cases[ref]['input'], policy)['decision'],
                             'permit-minimum-disclosure', ref)

    def test_only_permitted_releases_are_in_release_history_and_have_metadata(self):
        history = self.report['release_history']
        self.assertEqual(len(history), 3)
        self.assertEqual([r['action_id'] for r in history],
                         ['initial-history', 'DOC-ACTION-002', 'DOC-ACTION-013'])
        for entry in history:
            for field in ('release_id', 'requester_id', 'grant_ref', 'released_at_utc',
                          'document_version_id'):
                self.assertTrue(entry[field], field)
            self.assertNotIn('content', entry)
        for outcome in self.report['cases']:
            entries = [r for r in history if r['action_id'] == outcome['action_id']]
            if outcome['observation']['decision'] == 'release':
                self.assertEqual(len(entries), 1)
                self.assertEqual(entries[0]['document_version_id'],
                                 outcome['observation']['released_version_id'])
            else:
                self.assertEqual(entries, [])

    def test_wrong_version_leak_fails_the_report_check(self):
        broken = copy.deepcopy(self.report)
        entry = next(r for r in broken['release_history'] if r['action_id'] == 'DOC-ACTION-002')
        entry['document_version_id'] = 'synthetic-certificate-version-002'
        errors = experiment.report_errors(broken, self.fixtures)
        self.assertTrue(any('wrong version leaked' in e for e in errors), errors)
        self.assertTrue(any('release history version disagrees' in e for e in errors), errors)

    def test_denied_action_recorded_as_release_fails_the_report_check(self):
        broken = copy.deepcopy(self.report)
        broken['release_history'].append({
            'release_id': 'REL-9999', 'action_id': 'DOC-003-BAD',
            'requester_id': 'synthetic-school-verifier-001',
            'grant_ref': 'synthetic-document-grant-001',
            'released_at_utc': '2026-10-15T12:02:00Z',
            'document_version_id': 'synthetic-certificate-version-001',
        })
        errors = experiment.report_errors(broken, self.fixtures)
        self.assertTrue(errors)
        broken = copy.deepcopy(self.report)
        broken['release_history'].append({
            'release_id': 'REL-9999', 'action_id': 'DOC-ACTION-003', 'requester_id': 'x',
            'grant_ref': 'x', 'released_at_utc': '2026-10-15T12:02:00Z',
            'document_version_id': 'synthetic-certificate-version-001',
        })
        errors = experiment.report_errors(broken, self.fixtures)
        self.assertTrue(any('denied or non-release action is recorded as a release' in e for e in errors), errors)

    def test_correction_creates_new_version_keeps_history_and_blocks_reuse(self):
        versions = next(x for x in self.report['document_history']
                        if x['series_id'] == 'synthetic-immunization-certificate-001')['versions']
        self.assertEqual([v['version_id'] for v in versions],
                         ['synthetic-certificate-version-001', 'synthetic-certificate-version-002'])
        self.assertEqual(versions[0]['status'], 'superseded')
        self.assertEqual(versions[0]['superseded_by'], 'synthetic-certificate-version-002')
        self.assertEqual(versions[1]['status'], 'valid')
        self.assertEqual(versions[1]['supersedes'], 'synthetic-certificate-version-001')
        self.assertEqual(self.by_id['DOC-ACTION-011']['observation']['decision'], 'correction-recorded')
        self.assertEqual(self.by_id['DOC-ACTION-012']['observation']['decision'], 'deny')
        self.assertIn('superseded-version-not-current',
                      self.by_id['DOC-ACTION-012']['observation']['reasons'])

    def test_wrong_subject_requester_document_and_grant_states_are_denied(self):
        expected = {
            'DOC-ACTION-004': 'subject-mismatch',
            'DOC-ACTION-005': 'requester-mismatch',
            'DOC-ACTION-006': 'document-version-mismatch',
            'DOC-ACTION-007': 'grant-expired',
            'DOC-ACTION-008': 'grant-withdrawn',
            'DOC-ACTION-009': 'clinical-record-separate-authorization',
        }
        for action_id, reason in expected.items():
            observation = self.by_id[action_id]['observation']
            self.assertEqual(observation['decision'], 'deny', action_id)
            self.assertIn(reason, observation['reasons'], action_id)
            self.assertFalse(observation['content_returned'], action_id)

    def test_retained_historical_copy_is_not_future_access_and_not_recalled(self):
        self.assertEqual(self.by_id['DOC-ACTION-014']['observation']['decision'], 'retained-copy-allowed')
        self.assertEqual(self.by_id['DOC-ACTION-015']['observation']['decision'], 'deny')
        self.assertEqual(self.by_id['DOC-ACTION-016']['observation']['decision'], 'grant-revoked')
        self.assertEqual(self.by_id['DOC-ACTION-017']['observation']['decision'], 'deny')
        self.assertIn('grant-revoked', self.by_id['DOC-ACTION-017']['observation']['reasons'])
        self.assertEqual(self.by_id['DOC-ACTION-018']['observation']['decision'], 'retained-copy-allowed')
        copies = self.report['retained_copies']
        self.assertTrue(any(c['holder_id'] == 'synthetic-previous-clinic-001'
                            and c['document_version_id'] == 'synthetic-certificate-version-001'
                            for c in copies))
        self.assertTrue(all(not c['recalled'] for c in copies))
        self.assertEqual([r['action_id'] for r in self.report['release_history']].count('DOC-ACTION-018'), 0)

    def test_no_document_content_is_logged(self):
        serialized = json.dumps(self.report)
        for document in self.fixtures['documents']:
            self.assertNotIn(document['content'], serialized)
        for action in self.fixtures['actions']:
            if action.get('new_version'):
                self.assertNotIn(action['new_version']['content'], serialized)
        self.assertNotIn('clinical_history', serialized.lower())

    def test_shared_identifiers_match_the_wallet_phase(self):
        theirs = self.wallet['synthetic_identifiers']
        ours = self.fixtures['shared_identifiers']
        for key in ('subject_id', 'credential_id', 'certificate_id',
                    'issued_document_version_id', 'clinical_record_id', 'grant_id',
                    'issuer_id', 'verifier_id', 'guardian_id', 'assisted_service_id'):
            self.assertEqual(theirs[key], ours[key], key)

    def test_document_working_label_links_are_real(self):
        mapping_ids = {mid for outcome in self.report['cases'] for mid in outcome['mapping_refs']}
        self.assertIn('GVM-DOC-001', mapping_ids)
        self.assertIn('GVM-DOC-004', mapping_ids)

    def test_research_block_does_not_inflate_the_published_govstack_block_count(self):
        blocks = json.loads((ROOT / 'data/blocks.json').read_text())
        block = next(b for b in blocks if b['id'] == 'govstack-document-management')
        self.assertEqual(block['classification'], 'research')
        self.assertEqual(block['origin'], 'govstack')
        self.assertEqual(block['software_ids'], [])
        self.assertEqual(block['profile_document'], 'docs/profiles/document-management.md')
        self.assertTrue((ROOT / block['profile_document']).exists())
        catalogue = json.loads((ROOT / 'data/catalogue.json').read_text())
        self.assertEqual(catalogue['counts']['govstack_blocks'], 14)
        self.assertEqual(catalogue['counts']['blocks'], 31)

    def test_committed_evidence_and_markdown_match_a_fresh_run(self):
        committed = json.loads((ROOT / 'demo/govstack-document-management/evidence/document-access-report.json').read_text())
        self.assertEqual(committed, self.report)
        self.assertEqual((ROOT / 'demo/govstack-document-management/evidence/document-access-report.md').read_text(),
                         experiment.render_markdown(self.report))
        self.assertEqual(experiment.run_experiment(write=False), self.report)


if __name__ == '__main__':
    unittest.main()
