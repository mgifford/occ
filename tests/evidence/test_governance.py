"""Integrity checks for patient-centred governance data and public boundaries."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data'


def load(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


class GovernanceDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.governance = load('data/governance.json')
        cls.requirements = {r['id']: r for r in load('data/requirements.json')['items']}
        cls.gaps = {g['id']: g for g in load('data/gaps.json')['items']}
        cls.journeys = {j['id']: j for j in load('data/journeys.json')['items']}
        cls.software = {s['id']: s for s in load('data/software.json')}

    def test_principles_have_statement_evidence_and_limits(self):
        principles = self.governance['principles']
        self.assertGreaterEqual(len(principles), 12)
        for principle in principles:
            self.assertTrue(principle['statement'].strip())
            self.assertTrue(principle['evidence'])
            self.assertTrue(principle['limitations'])
            for evidence in principle['evidence']:
                self.assertRegex(evidence['url'], r'^https?://')
                self.assertEqual(len(evidence['checked_at']), 10)

    def test_standards_assessment_fields_are_complete(self):
        standards = self.governance['standards']
        self.assertGreaterEqual(len(standards), 17)
        required = ('intended_purpose', 'specification_status', 'implementation_maturity',
                    'governance_model', 'licensing', 'interoperability_boundaries',
                    'security_assumptions', 'identity_assumptions', 'policy_representation',
                    'policy_enforcement', 'revocation', 'offline_limitations',
                    'relationship_to_other_standards', 'independent_implementation_evidence',
                    'gaps', 'sources', 'checked_at')
        for standard in standards:
            for field in required:
                self.assertIn(field, standard, standard['id'])
            self.assertTrue(standard['sources'])
            self.assertNotIn('verified', standard['independent_implementation_evidence'].lower().split()[:1])

    def test_principle_references_resolve(self):
        question_ids = {r['id'] for r in self.governance['research_questions']}
        oln_ids = {o['id'] for o in self.governance['related_oln']}
        for principle in self.governance['principles']:
            for rid in principle['related_requirements']:
                self.assertIn(rid, self.requirements, (principle['id'], rid))
            for jid in principle['related_journeys']:
                self.assertIn(jid, self.journeys, (principle['id'], jid))
            for qid in principle['unresolved_question_ids']:
                self.assertIn(qid, question_ids, (principle['id'], qid))
            for oid in principle['related_oln']:
                self.assertIn(oid, oln_ids, (principle['id'], oid))

    def test_research_questions_resolve_to_gaps_and_software(self):
        for question in self.governance['research_questions']:
            for gid in question['gap_ids']:
                self.assertIn(gid, self.gaps, (question['id'], gid))
            for sid in question['upstream_projects']:
                self.assertIn(sid, self.software, (question['id'], sid))

    def test_procurement_acceptance_reuses_requirement_ids(self):
        for acceptance in self.governance['procurement_acceptance']:
            self.assertIn(acceptance['requirement_id'], self.requirements)
            self.assertTrue(acceptance['acceptance_evidence'])
            self.assertTrue(acceptance['negative_case'])
        self.assertEqual(len({a['requirement_id'] for a in self.governance['procurement_acceptance']}),
                         len(self.governance['procurement_acceptance']))

    def test_lifecycle_and_revocation_are_explicit(self):
        self.assertGreaterEqual(len(self.governance['lifecycle_events']), 14)
        self.assertGreaterEqual(len(self.governance['revocation_classes']), 7)
        for item in self.governance['revocation_classes']:
            self.assertTrue(item['proposed_maximum_delay'])
            self.assertTrue(item['risks'])
            self.assertTrue(item['compensating_controls'])
        joined = ' '.join(item['proposed_maximum_delay'] for item in self.governance['revocation_classes']).lower()
        self.assertIn('proposed', joined)

    def test_cross_border_journeys_are_synthetic_and_have_stages(self):
        for journey_id in ('cross-border-continuity-of-care', 'cross-border-childhood-immunization'):
            journey = self.journeys[journey_id]
            self.assertTrue(journey.get('synthetic_only'))
            self.assertGreaterEqual(len(journey.get('stages', [])), 5)
            for stage in journey['stages']:
                self.assertTrue(stage.get('demonstration'))
                self.assertTrue(stage.get('authorization'))
                self.assertTrue(stage.get('evidence'))

    def test_experiment_is_labelled_synthetic_and_not_validated(self):
        experiment = self.governance['experiment']
        self.assertTrue(experiment['synthetic_only'])
        self.assertEqual(experiment['production_readiness'], 'not_assessed')
        self.assertGreaterEqual(len(experiment['negative_cases']), 14)
        report = load('demo/authorization/evidence/authorization-report.json')
        self.assertTrue(report['synthetic_only'])
        self.assertFalse(report['clinical_validation_claimed'])
        self.assertEqual(report['production_readiness'], 'not_assessed')
        self.assertTrue(report['summary']['negative_cases_all_passed'])

    def test_governance_file_contains_no_credential_values(self):
        text = json.dumps(self.governance).lower()
        self.assertNotIn('client_secret', text)
        self.assertNotIn('access_token_value', text)
        self.assertNotIn('"password":', text)
        self.assertNotIn('"token_id":', text)

    def test_optional_oln_records_carry_verification(self):
        for record in self.governance['related_oln']:
            self.assertIn(record['verification'], {'unverified', 'partially-verified', 'verified', 'unknown'})
            self.assertRegex(record['url'], r'^https://mgifford\.github\.io/oln/records/')

    def test_gap_governance_links_resolve(self):
        principle_ids = {p['id'] for p in self.governance['principles']}
        question_ids = {r['id'] for r in self.governance['research_questions']}
        for gap in self.gaps.values():
            for pid in gap.get('related_governance', []):
                self.assertIn(pid, principle_ids, (gap['id'], pid))
            for qid in gap.get('research_question_ids', []):
                self.assertIn(qid, question_ids, (gap['id'], qid))


if __name__ == '__main__':
    unittest.main()
