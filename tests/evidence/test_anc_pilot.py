"""Tests for the bounded synthetic ANC blood-pressure mapping check."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import anc_pilot  # noqa: E402


def _load(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


class AncPilotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report, cls.compositions = anc_pilot.run_pilot(write=False)
        cls.mapping = _load('demo/anc-pilot/mapping.json')
        cls.template = _load('demo/anc-pilot/template-contract.json')
        cls.fixtures = _load('demo/anc-pilot/fixtures/synthetic-cases.json')
        cls.contacts = {c['contact_id']: c for c in cls.report['contacts']}
        cls.women = {w['woman_id']: w for w in cls.report['women']}

    def test_mapping_is_candidate_and_linked_to_source(self):
        self.assertEqual(self.mapping['status'], 'proposed-not-tested')
        self.assertEqual(anc_pilot.validate_mapping(self.mapping, self.template), [])
        self.assertEqual(self.mapping['indicator']['code'], 'ANC.IND.7')
        self.assertIn('definition', self.mapping['indicator']['ambiguity'].lower())
        self.assertEqual(len(self.mapping['indicator']['closure_reasons']), 7)
        ids = {e['dak_id'] for e in self.mapping['elements']}
        self.assertEqual(ids, {'ANC.B8.DE17', 'ANC.B8.DE19', 'ANC.B8.DE20', 'ANC.B8.DE21'})
        workbooks = {w['file']: w for w in self.mapping['sources']['dak']['workbooks']}
        self.assertEqual(workbooks['WHO-SRH-21.1-eng.xlsx']['handle'], 'https://iris.who.int/handle/10665/339740')
        self.assertEqual(workbooks['WHO-SRH-21.3-eng.xlsx']['handle'], 'https://iris.who.int/handle/10665/339742')
        self.assertEqual(len(workbooks['WHO-SRH-21.1-eng.xlsx']['sha256']), 64)
        self.assertEqual(self.mapping['sources']['dak']['licence'], 'CC BY-NC-SA 3.0 IGO')

    def test_mapping_validation_rejects_claims_it_should_not_make(self):
        broken = json.loads(json.dumps(self.mapping))
        broken['status'] = 'reviewed'
        errors = anc_pilot.validate_mapping(broken, self.template)
        self.assertTrue(any('status' in e for e in errors))
        broken = json.loads(json.dumps(self.mapping))
        broken['elements'][0]['loinc'] = '0000-0'
        errors = anc_pilot.validate_mapping(broken, self.template)
        self.assertTrue(any('LOINC' in e for e in errors))

    def test_every_fixture_contact_is_accounted_for(self):
        fixture_contacts = [c for w in self.fixtures['women'] for c in w['contacts']]
        self.assertEqual(len(self.report['contacts']), len(fixture_contacts))
        self.assertEqual(self.report['summary']['contacts'], len(fixture_contacts))
        self.assertEqual(self.report['summary']['women'], len(self.fixtures['women']))
        outcomes = [c['outcome'] for c in self.report['contacts']]
        self.assertEqual(outcomes.count('valid-measurement'), 5)
        self.assertEqual(outcomes.count('not-measured'), 1)
        self.assertEqual(outcomes.count('rejected'), 2)

    def test_synthetic_indicator_uses_the_computation_and_reports_the_ambiguity(self):
        summary = self.report['summary']
        self.assertEqual(summary['denominator_women'], 5)
        self.assertEqual(summary['numerator_women'], 2)
        self.assertEqual(summary['synthetic_proportion_percent'], 40.0)
        self.assertEqual(self.report['indicator_interpretation']['denominator_basis'], 'computation')
        self.assertIn('definition', self.report['indicator_interpretation']['definition_ambiguity'].lower())

    def test_out_of_range_and_missing_not_taken_flag_are_rejected(self):
        self.assertEqual(self.contacts['SYN-ANC-04-C1']['outcome'], 'rejected')
        self.assertIn('initial_systolic_outside_dak_range', self.contacts['SYN-ANC-04-C1']['reasons'])
        self.assertEqual(self.contacts['SYN-ANC-06-C1']['outcome'], 'rejected')
        self.assertIn('no_measurement_and_no_not_taken_flag', self.contacts['SYN-ANC-06-C1']['reasons'])

    def test_not_measured_case_is_not_confused_with_missing_data(self):
        contact = self.contacts['SYN-ANC-03-C1']
        self.assertEqual(contact['outcome'], 'not-measured')
        self.assertEqual(contact['not_taken_reason'], 'cuff_not_available')
        self.assertEqual(contact['measurements'], [])
        self.assertTrue(self.women['SYN-ANC-03']['in_denominator'])
        self.assertFalse(self.women['SYN-ANC-03']['has_valid_measurement'])
        self.assertFalse(self.women['SYN-ANC-03']['in_numerator'])

    def test_open_record_is_excluded_from_the_denominator(self):
        woman = self.women['SYN-ANC-05']
        self.assertEqual(woman['exclusion_reason'], 'record_not_closed')
        self.assertFalse(woman['in_denominator'])
        self.assertTrue(woman['has_valid_measurement'])
        self.assertFalse(woman['in_numerator'])

    def test_repeat_measurement_counts_once_for_the_woman(self):
        contact = self.contacts['SYN-ANC-02-C2']
        self.assertEqual([m['role'] for m in contact['measurements']], ['initial', 'repeat'])
        self.assertTrue(self.women['SYN-ANC-02']['in_numerator'])
        self.assertEqual(self.report['summary']['valid_measurement_events'], 6)
        self.assertEqual(self.report['summary']['valid_measurement_contacts'], 5)

    def test_compositions_cover_only_valid_measurement_contacts(self):
        compositions = self.compositions['compositions']
        self.assertEqual(len(compositions), 5)
        self.assertEqual(
            [c['uid']['value'] for c in compositions],
            ['SYN-ANC-01-C1::synthetic:1', 'SYN-ANC-01-C2::synthetic:1',
             'SYN-ANC-02-C1::synthetic:1', 'SYN-ANC-02-C2::synthetic:1',
             'SYN-ANC-05-C1::synthetic:1'],
        )
        multi = next(c for c in compositions if c['uid']['value'] == 'SYN-ANC-02-C2::synthetic:1')
        events = multi['content'][0]['data']['events']
        self.assertEqual(len(events), 2)
        self.assertEqual(multi['content'][0]['archetype_node_id'], 'openEHR-EHR-OBSERVATION.blood_pressure.v2')
        elements = events[0]['data']['items']
        self.assertEqual([e['archetype_node_id'] for e in elements], ['at0004', 'at0005'])
        self.assertEqual(elements[0]['value']['units'], 'mm[Hg]')

    def test_structural_success_is_not_claimed_as_clinical_or_cdr_evidence(self):
        self.assertEqual(self.report['status'], 'synthetic-check-only')
        self.assertEqual(self.compositions['status'], 'illustrative-not-conformance-tested')
        self.assertEqual(self.template['status'], 'illustrative-not-an-official-openEHR-template')
        self.assertTrue(any('No EHRbase' in x for x in self.report['limits']))
        self.assertTrue(any('not clinically reviewed' in x for x in self.report['limits']))
        self.assertIn('not an EHRbase', self.report['note'])

    def test_generated_evidence_is_deterministic(self):
        second_report, second_compositions = anc_pilot.run_pilot(write=False)
        self.assertEqual(self.report, second_report)
        self.assertEqual(self.compositions, second_compositions)

    def test_committed_evidence_matches_a_fresh_run(self):
        committed_report = _load('demo/anc-pilot/evidence/report.json')
        committed_compositions = _load('demo/anc-pilot/evidence/illustrative-compositions.json')
        self.assertEqual(committed_report, self.report)
        self.assertEqual(committed_compositions, self.compositions)


if __name__ == '__main__':
    unittest.main()
