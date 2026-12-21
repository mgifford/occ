"""Offline checks for the CaboLabs EHRServer adapter and its recorded finding."""
import json
import sys
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import lhr_assessment_cabolabs as cab  # noqa: E402

NS = {'o': 'http://schemas.openehr.org/v1',
      'xsi': 'http://www.w3.org/2001/XMLSchema-instance'}


class CaboLabsAdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol = json.loads((ROOT / 'demo/lhr-assessment/protocol.json').read_text())
        cls.content = json.loads(
            (ROOT / cls.protocol['canonical_content']['path']).read_text())

    def test_dry_run_hashes_match(self):
        report = cab.dry_run()
        self.assertTrue(report['fixture_checks']['canonical_content_sha256_matches'])
        self.assertTrue(report['fixture_checks']['template_sha256_matches'])
        self.assertEqual(report['report_type'], 'assessment-kit-plan')

    def test_creation_xml_names_the_template_and_orders_quantity_fields(self):
        xml = cab.build_versions_xml(self.content, 'creation',
                                     contribution_uid='11111111-1111-4111-8111-111111111111',
                                     when=datetime(2026, 12, 21, tzinfo=timezone.utc))
        root = ET.fromstring(xml)
        version = root.find('o:version', NS)
        self.assertEqual(version.attrib['{http://www.w3.org/2001/XMLSchema-instance}type'],
                         'ORIGINAL_VERSION')
        data = version.find('o:data', NS)
        self.assertEqual(data.attrib['archetype_node_id'],
                         'openEHR-EHR-COMPOSITION.encounter.v1')
        self.assertEqual(
            data.find('o:archetype_details/o:template_id/o:value', NS).text,
            'occ-anc-blood-pressure.v0.1.0')
        quantity = data.find('.//o:value[@xsi:type="DV_QUANTITY"]', NS)
        self.assertEqual([child.tag.split('}')[-1] for child in quantity],
                         ['magnitude', 'units'])
        self.assertEqual(quantity.find('o:magnitude', NS).text, '118.0')
        self.assertIsNone(version.find('o:preceding_version_uid', NS))
        self.assertIsNone(data.find('o:uid', NS))
        self.assertEqual(
            version.find('o:commit_audit/o:change_type/o:value', NS).text, 'creation')

    def test_modification_xml_carries_preceding_uid_and_composition_uid(self):
        xml = cab.build_versions_xml(self.content, 'modification',
                                     preceding_uid='a::OCC_ASSESSMENT::1',
                                     object_uid='b',
                                     contribution_uid='22222222-2222-4222-8222-222222222222',
                                     when=datetime(2026, 12, 21, tzinfo=timezone.utc))
        version = ET.fromstring(xml).find('o:version', NS)
        self.assertEqual(
            version.find('o:preceding_version_uid/o:value', NS).text,
            'a::OCC_ASSESSMENT::1')
        data = version.find('o:data', NS)
        self.assertEqual(data.find('o:uid/o:value', NS).text, 'b')
        self.assertEqual(
            version.find('o:commit_audit/o:change_type/o:value', NS).text,
            'modification')
        self.assertEqual(
            version.find('o:commit_audit/o:change_type/o:defining_code/o:code_string', NS).text,
            '251')

    def test_recorded_run_passes_thirteen_checks_and_records_stale_read(self):
        report = json.loads(
            (ROOT / 'demo/lhr-assessment/evidence/cabolabs-run.json').read_text())
        self.assertEqual(report['software']['name'], 'CaboLabs EHRServer')
        self.assertEqual(report['status'], 'completed-with-findings')
        self.assertFalse(report['passed'])
        failed = [c for c in report['checks'] if c['result'] == 'fail']
        self.assertEqual([c['id'] for c in failed], ['corrected_version_retrievable'])
        self.assertEqual(failed[0]['observed']['version_uid'], report['version_1_uid'])
        self.assertEqual(failed[0]['observed']['systolic'], 118.0)
        self.assertEqual(report['after_v2_read']['systolic'], 118.0)
        self.assertEqual(sum(c['result'] == 'pass' for c in report['checks']), 13)
        self.assertTrue(any('not independent verification' in x for x in report['limitations']))

    def test_storage_corroboration_has_both_versions_and_values(self):
        report = json.loads(
            (ROOT / 'demo/lhr-assessment/evidence/cabolabs-storage-check.json').read_text())
        self.assertEqual(report['composition_index']['rows'], 2)
        self.assertEqual(report['composition_index']['last_version_values'], [False, True])
        self.assertEqual([v['systolic_mmhg'] for v in report['version_rows']], [118.0, 120.0])
        self.assertEqual([v['change_type'] for v in report['version_rows']],
                         ['creation', 'modification'])


if __name__ == '__main__':
    unittest.main()
