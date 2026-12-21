"""Triage covers every record; recorded results stay scoped and evidence-backed."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(path):
    return json.loads((ROOT / path).read_text())


class AssessmentProgrammeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.software = load('data/software.json')
        cls.triage = load('data/assessment-triage.json')
        cls.assessments = load('data/assessments.json')['items']
        cls.requirements = load('data/requirements.json')['items']
        cls.software_ids = {s['id'] for s in cls.software}
        cls.by_id = {s['id']: s for s in cls.software}
        cls.blocks_with_requirements = {r['block_id'] for r in cls.requirements}
        cls.tracks = {t['id']: t for t in cls.triage['tracks']}
        cls.items = {i['software_id']: i for i in cls.triage['items']}

    def test_triage_routes_every_software_record_once(self):
        self.assertEqual(len(self.triage['items']), len(self.items))
        self.assertEqual(set(self.items), self.software_ids)
        self.assertEqual(set(self.tracks), {
            'requirement-test', 'component-test', 'document-review', 'requirements-gap'})
        self.assertTrue(all(track['description'] for track in self.tracks.values()))
        self.assertTrue(all(item.get('note', '').strip() for item in self.items.values()))

    def test_routes_and_queues_use_the_declared_values(self):
        allowed_queues = {'first-wave', 'queued', 'waiting-on-requirements'}
        for item in self.items.values():
            self.assertIn(item['track'], self.tracks)
            self.assertIn(item['queue'], allowed_queues)
            if item['queue'] == 'first-wave':
                self.assertEqual(item['track'], 'requirement-test')

    def test_requirement_routes_are_possible_only_for_blocks_with_requirements(self):
        for sid, item in self.items.items():
            blocks = {i['block_id'] for i in self.by_id[sid]['implementations']}
            has_requirement = bool(blocks & self.blocks_with_requirements)
            if item['track'] == 'requirement-test':
                self.assertTrue(has_requirement, sid)
            if item['track'] == 'requirements-gap':
                self.assertFalse(has_requirement, sid)

    def test_first_wave_matches_assessment_records(self):
        first_wave = {sid for sid, item in self.items.items() if item['queue'] == 'first-wave'}
        self.assertEqual(first_wave, {a['software_id'] for a in self.assessments})

    def test_results_are_scoped_to_automated_api_tests_not_independent_verification(self):
        by_software = {a['software_id']: a for a in self.assessments}
        self.assertEqual(by_software['ehrbase']['result'], 'pass')
        self.assertEqual(by_software['cabolabs-ehrserver']['result'], 'partial')
        self.assertEqual(by_software['hapi-fhir']['result'], 'pass')
        self.assertEqual(by_software['ferroehr']['result'], 'pass')
        self.assertEqual(by_software['opencr']['result'], 'partial')
        self.assertEqual(by_software['snowstorm']['result'], 'pass')
        self.assertEqual(by_software['x-road']['result'], 'partial')
        for a in (by_software['ehrbase'], by_software['cabolabs-ehrserver'],
                  by_software['hapi-fhir'], by_software['ferroehr'], by_software['opencr'],
                  by_software['snowstorm'], by_software['x-road']):
            self.assertEqual(a['assessment_type'], 'api-test')
            self.assertEqual(a['evidence_type'], 'automated-test')
            self.assertEqual(a['assessor_independence'], 'none')
            self.assertTrue(a['assessment_date'])
            self.assertTrue(a['artifacts'])
            self.assertTrue(a['limitations'])

    def test_recorded_result_artifacts_exist(self):
        result_records = [a for a in self.assessments if a['result'] != 'not-tested']
        for a in result_records:
            for artifact in a['artifacts']:
                self.assertTrue((ROOT / artifact).exists(), (a['id'], artifact))

    def test_assessment_plans_name_real_requirements_and_software(self):
        requirement_ids = {r['id'] for r in self.requirements}
        for a in self.assessments:
            self.assertIn(a['software_id'], self.software_ids)
            self.assertTrue(a['requirement_ids'])
            self.assertTrue(set(a['requirement_ids']) <= requirement_ids, a['id'])
            self.assertTrue(a['acceptance_criteria'], a['id'])

    def test_lhr_records_use_the_same_protocol(self):
        lhr = [a for a in self.assessments if a.get('kit_id') == 'occ-lhr-r001']
        self.assertEqual({a['software_id'] for a in lhr},
                         {'ehrbase', 'cabolabs-ehrserver', 'ferroehr'})
        for a in lhr:
            self.assertEqual(a['block_id'], 'lhr')
            self.assertEqual(a['requirement_ids'], ['OCC-LHR-R001'])
            self.assertEqual(a['acceptance_criteria'], lhr[0]['acceptance_criteria'])

    def test_registry_result_uses_the_registry_kit_and_requirement(self):
        registry = next(a for a in self.assessments if a['software_id'] == 'opencr')
        self.assertEqual(registry['kit_id'], 'occ-registry-r001')
        self.assertEqual(registry['requirement_ids'], ['OCC-REGISTRY-R001'])

    def test_terminology_result_uses_the_terminology_kit_and_requirement(self):
        term = next(a for a in self.assessments if a['software_id'] == 'snowstorm')
        self.assertEqual(term['kit_id'], 'occ-terminology-r002')
        self.assertEqual(term['requirement_ids'], ['OCC-TERMINOLOGY-R002'])

    def test_mediator_result_uses_the_mediator_kit_and_requirement(self):
        mediator = next(a for a in self.assessments if a['software_id'] == 'x-road')
        self.assertEqual(mediator['kit_id'], 'occ-information-mediator-r001')
        self.assertEqual(mediator['requirement_ids'], ['OCC-GOVSTACK-INFORMATION-MEDIATOR-R001'])

    def test_exchange_result_uses_the_exchange_kit_and_requirement(self):
        exchange = next(a for a in self.assessments if a['software_id'] == 'hapi-fhir')
        self.assertEqual(exchange['kit_id'], 'occ-exchange-r001')
        self.assertEqual(exchange['block_id'], 'exchange')
        self.assertEqual(exchange['requirement_ids'], ['OCC-EXCHANGE-R001'])

    def test_blanket_unevaluated_text_is_not_a_project_limitation(self):
        old = 'OCC conformance has not been evaluated.'
        for s in self.software:
            self.assertNotIn(old, s['review']['limitations'], s['id'])

    def test_recorded_runs_are_scoped_and_not_independent(self):
        report = load('demo/lhr-assessment/evidence/ehrbase-run.json')
        self.assertEqual(report['kit_id'], 'occ-lhr-r001')
        self.assertTrue(report['passed'])
        self.assertEqual(report['report_type'], 'assessment-kit-run')
        self.assertIn('not independent verification', ' '.join(report['limitations']))
        cabolabs = load('demo/lhr-assessment/evidence/cabolabs-run.json')
        self.assertEqual(cabolabs['status'], 'completed-with-findings')
        self.assertEqual([c['id'] for c in cabolabs['checks'] if c['result'] == 'fail'],
                         ['corrected_version_retrievable'])
        self.assertIn('Seven assessment records, all local automated API-test results',
                      load('data/assessments.json')['note'])


if __name__ == '__main__':
    unittest.main()
