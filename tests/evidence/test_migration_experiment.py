"""Tests for the bounded synthetic legacy migration experiment."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import migration_experiment as experiment  # noqa: E402


class MigrationExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report, cls.compositions, cls.fhir, cls.quarantine = experiment.run_experiment(write=False)
        cls.fixtures = json.loads((ROOT / 'demo' / 'migration' / 'fixtures' / 'fixtures.json').read_text())

    def test_all_source_records_are_accounted_for(self):
        self.assertEqual(self.report['summary']['source_records'], len(self.fixtures['records']))
        outcomes = self.report['summary']['outcomes']
        self.assertEqual(sum(outcomes.values()), len(self.fixtures['records']))
        self.assertEqual(len(self.report['records']), len(self.fixtures['records']))

    def test_expected_fixture_outcomes_are_met(self):
        self.assertTrue(self.report['summary']['expected_outcomes_met'], self.report['summary']['fixture_expectation_mismatches'])

    def test_no_record_is_silently_discarded(self):
        exported = [r for r in self.report['records'] if r['validation_outcome'] in ('accepted', 'transformed')]
        not_exported = [r for r in self.report['records'] if r['validation_outcome'] in ('rejected', 'quarantined', 'unsupported')]
        self.assertEqual(len(exported), len(self.compositions))
        self.assertEqual(len(exported), len(self.fhir))
        self.assertEqual(len(not_exported), len(self.quarantine))
        self.assertTrue(all(r['reasons'] for r in not_exported))
        self.assertTrue(all(r['fields_lost'] == [] for r in self.report['records']))

    def test_duplicate_identifiers_quarantine_instead_of_overwriting(self):
        duplicates = [r for r in self.report['records'] if 'duplicate_reading_id' in r['reasons']]
        self.assertEqual(len(duplicates), 1)
        self.assertEqual(duplicates[0]['validation_outcome'], 'quarantined')
        self.assertIsNone(duplicates[0]['target_identifier'])

    def test_conflicting_observations_require_review(self):
        conflicts = [r for r in self.report['records'] if 'conflicting_observation' in r['reasons']]
        self.assertEqual(len(conflicts), 2)
        self.assertTrue(all(r['validation_outcome'] == 'quarantined' for r in conflicts))
        self.assertTrue(all(r['required_clinical_review'] for r in conflicts))

    def test_unsupported_construct_is_preserved(self):
        unsupported = [r for r in self.report['records'] if r['validation_outcome'] == 'unsupported']
        self.assertEqual(len(unsupported), 1)
        self.assertIn('record_kind:ambulatory_24h_profile', unsupported[0]['fields_unsupported'])
        q = [x for x in self.quarantine if x['classification'] == 'unsupported']
        self.assertEqual(len(q), 1)
        self.assertEqual(q[0]['source_record']['reading_id'], 'R012')

    def test_structural_success_is_not_claimed_as_clinical_correctness(self):
        self.assertFalse(self.report['clinical_accuracy_claimed'])
        self.assertEqual(self.report['production_readiness'], 'not_assessed')
        self.assertTrue(all(r['clinical_review_status'] == 'not-performed' for r in self.report['records']))
        self.assertTrue(all(r['required_clinical_review'] for r in self.report['records']
                            if r['validation_outcome'] in ('transformed', 'rejected', 'quarantined', 'unsupported')))

    def test_generated_evidence_is_deterministic(self):
        second, _, _, _ = experiment.run_experiment(write=False)
        self.assertEqual(self.report['summary'], second['summary'])
        self.assertEqual(self.report['records'], second['records'])

    def test_committed_evidence_matches_a_fresh_run(self):
        committed = json.loads((ROOT / 'demo' / 'migration' / 'evidence' / 'reconciliation-report.json').read_text())
        self.assertEqual(committed['summary'], self.report['summary'])
        self.assertEqual(committed['records'], self.report['records'])
        self.assertEqual(committed['fixture_file_sha256'], self.report['fixture_file_sha256'])


if __name__ == '__main__':
    unittest.main()
