"""Tests for the EHRbase preflight staging of the ANC blood-pressure pilot."""
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import anc_ehrbase_check as check  # noqa: E402


class AncEhrbaseCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report, _ = check.anc_pilot.run_pilot(write=False)
        cls.plan = check.build_plan(cls.report)
        cls.queries = check.queries()

    def test_plan_expectations_match_the_synthetic_check(self):
        expected = self.plan['expected']
        self.assertEqual(expected, {
            'ehrs_created': 6,
            'compositions_created': 5,
            'woman_ehrs_with_composition': 3,
            'aql_row_count': 5,
            'aql_distinct_ehrs': 3,
            'draft_aql_count': 3,
        })
        self.assertEqual(len(self.plan['ehrs']), 6)
        self.assertEqual(len(self.plan['compositions']), 5)

    def test_plan_includes_only_valid_measurement_contacts(self):
        ids = {c['contact_id'] for c in self.plan['compositions']}
        self.assertEqual(ids, {'SYN-ANC-01-C1', 'SYN-ANC-01-C2', 'SYN-ANC-02-C1',
                               'SYN-ANC-02-C2', 'SYN-ANC-05-C1'})
        self.assertNotIn('SYN-ANC-03-C1', ids)  # not measured
        self.assertNotIn('SYN-ANC-04-C1', ids)  # out of range
        self.assertNotIn('SYN-ANC-06-C1', ids)  # no measurement, no not-taken flag

    def test_flat_composition_uses_the_initial_reading_and_template_paths(self):
        comp = next(c for c in self.plan['compositions'] if c['contact_id'] == 'SYN-ANC-02-C2')
        flat = comp['flat']
        t = check.TEMPLATE_ID
        self.assertEqual(flat[f'{t}/blood_pressure/systolic|magnitude'], 148.0)
        self.assertEqual(flat[f'{t}/blood_pressure/diastolic|magnitude'], 94.0)
        self.assertNotEqual(flat[f'{t}/blood_pressure/systolic|magnitude'], 138.0)  # repeat omitted
        self.assertEqual(flat[f'{t}/blood_pressure/systolic|unit'], 'mm[Hg]')
        self.assertEqual(flat[f'{t}/blood_pressure/diastolic|unit'], 'mm[Hg]')
        self.assertEqual(flat[f'{t}/category|value'], 'event')
        self.assertEqual(flat[f'{t}/context/setting|value'], 'home')
        self.assertTrue(all(key.startswith(t + '/') for key in flat))
        self.assertNotIn('repeat', json.dumps(flat).lower())

    def test_queries_are_scoped_to_the_template_and_draft_aql_is_stripped(self):
        row_q = self.queries['row_query']
        self.assertIn(f"template_id/value = '{check.TEMPLATE_ID}'", row_q)
        self.assertIn('openEHR-EHR-COMPOSITION.encounter.v1', row_q)
        self.assertIn('openEHR-EHR-OBSERVATION.blood_pressure.v2', row_q)
        self.assertEqual(check.FLAT_MEDIA, 'application/openehr.wt.flat.schema+json')
        draft = self.queries['draft_aql']
        self.assertNotIn('--', draft)
        self.assertIn('openEHR-EHR-OBSERVATION.blood_pressure.v2', draft)
        self.assertIn('count(DISTINCT', draft)
        self.assertNotIn('IS NOT NULL', draft)

    def test_flat_composition_path_supplies_the_template_id(self):
        path = check.composition_path('ehr-123')
        self.assertIn('/ehr/ehr-123/composition?templateId=', path)
        self.assertTrue(path.endswith(check.TEMPLATE_ID))

    def test_derived_template_is_trimmed_and_attributed(self):
        ns = '{http://schemas.openehr.org/v1}'
        root = ET.parse(check.TEMPLATE_PATH).getroot()
        ids = []
        for tid in root.iter(ns + 'template_id'):
            value = tid.find(ns + 'value')
            ids.append(value.text if value is not None else None)
        self.assertTrue(ids and all(x == check.TEMPLATE_ID for x in ids))
        definition = root.find(ns + 'definition')
        content = None
        for attr in definition.findall(ns + 'attributes'):
            if attr.findtext(ns + 'rm_attribute_name') == 'content':
                content = attr
        children = content.findall(ns + 'children')
        self.assertEqual(len(children), 1)
        self.assertEqual(children[0].findtext(ns + 'archetype_id/' + ns + 'value'),
                         'openEHR-EHR-OBSERVATION.blood_pressure.v2')
        root_aid = definition.findtext(ns + 'archetype_id/' + ns + 'value')
        self.assertEqual(root_aid, 'openEHR-EHR-COMPOSITION.encounter.v1')
        root_terms = [t for t in definition.findall(ns + 'term_definitions') if t.get('code') == 'at0000']
        self.assertEqual(len(root_terms), 1)
        texts = [i.text for i in root_terms[0].findall(ns + 'items') if i.get('id') == 'text']
        self.assertEqual(texts, [check.TEMPLATE_ID])
        metadata = ' '.join((e.text or '') for e in root.iter(ns + 'other_details'))
        self.assertIn('8ead786f9486426beb5ede1f57fe139c32f89e83', metadata)
        self.assertIn('MIT', metadata)
        licence = (check.TEMPLATE_PATH.parent / 'LICENSE-UPSTREAM-vital_signs_basic.txt').read_text()
        self.assertIn('MIT License', licence)
        self.assertIn('deak.ai', licence)

    def test_dry_run_writes_a_plan_without_claiming_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'plan.json'
            run = check.execute(dry_run=True, out=out)
            self.assertEqual(run['status'], 'dry-run-not-executed')
            self.assertIsNone(run['passed'])
            self.assertNotIn('steps', run)
            written = json.loads(out.read_text())
            self.assertEqual(written['expected']['compositions_created'], 5)
            self.assertEqual(len(written['plan']['compositions']), 5)
            self.assertEqual(written['plan']['compositions'][0]['flat'][
                f"{check.TEMPLATE_ID}/blood_pressure/systolic|unit"], 'mm[Hg]')

    def test_wait_for_ehrbase_retries_connection_resets(self):
        class FakeClient:
            def __init__(self):
                self.calls = 0

            def get(self, path):
                self.calls += 1
                if self.calls == 1:
                    raise ConnectionResetError(54, 'Connection reset by peer')
                return 200, b'[]', {}

        sleeps = []
        client = FakeClient()
        result = check.wait_for_ehrbase(client, 5, sleep=sleeps.append)
        self.assertEqual(client.calls, 2)
        self.assertEqual(result['status'], 200)
        self.assertEqual(result['attempts'], 2)
        self.assertEqual(len(sleeps), 1)

    def test_wait_for_ehrbase_times_out_instead_of_crashing(self):
        class FailingClient:
            def get(self, path):
                raise ConnectionResetError(54, 'Connection reset by peer')

        with self.assertRaises(TimeoutError):
            check.wait_for_ehrbase(FailingClient(), 0, sleep=lambda _: None)

    def test_template_id_in_file_matches_the_constant(self):
        self.assertEqual(check.template_id_from_opt(), check.TEMPLATE_ID)
        self.assertIn(check.TEMPLATE_ID, check.TEMPLATE_PATH.name)


if __name__ == '__main__':
    unittest.main()
