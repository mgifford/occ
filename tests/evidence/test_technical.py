"""Tests for Technical Profile data and deterministic detection rules."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import technical_snapshot as technical  # noqa: E402


class TechnicalDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / 'data' / 'software-technical.json').read_text())
        cls.kafka = next(item for item in cls.data['items'] if item['software_id'] == 'apache-kafka')

    def test_one_record_per_snapshot_software(self):
        ids = [item['software_id'] for item in self.data['items']]
        self.assertEqual(len(ids), 47)
        self.assertEqual(len(ids), len(set(ids)))
        catalogue = json.loads((ROOT / 'data' / 'software.json').read_text())
        self.assertTrue(set(ids).issubset({s['id'] for s in catalogue}))
        self.assertEqual(len(catalogue), 71)

    def test_kafka_profile_is_measured_and_provenanced(self):
        self.assertEqual(self.kafka['coverage']['state'], 'partial')
        languages = {t['id'] for t in self.kafka['technologies'] if t['category'] == 'language'}
        self.assertTrue({'java', 'scala', 'python'} <= languages)
        ids = {t['id'] for t in self.kafka['technologies']}
        self.assertIn('gradle', ids)
        self.assertIn('kafka-client', ids)
        for tech in self.kafka['technologies']:
            self.assertTrue(tech['id'])
            self.assertTrue(tech['category'])
            self.assertTrue(tech['technical_role'])
            self.assertTrue(tech['evidence']['source'])
            self.assertTrue(tech['evidence']['method'])
            self.assertEqual(tech['scope']['software_id'], 'apache-kafka')

    def test_unmeasured_records_are_explicit(self):
        measured = [item for item in self.data['items'] if item['coverage']['state'] != 'not-measured']
        unmeasured = [item for item in self.data['items'] if item['coverage']['state'] == 'not-measured']
        self.assertEqual(len(measured), 43)
        self.assertEqual(len(unmeasured), 4)
        for item in unmeasured:
            self.assertEqual(item['technologies'], [])


class DetectionRuleTests(unittest.TestCase):
    def test_npm_dependencies_and_dev_dependencies(self):
        payload = json.dumps({'dependencies': {'react': '^18'},
                              'devDependencies': {'axe-core': '^4', 'jest': '^29'}})
        hits = technical.parse_json_dependencies(payload, 'npm')
        by_id = {hit[0]: hit for hit in hits}
        self.assertEqual(by_id['react'][3], 'runtime')
        self.assertEqual(by_id['axe-core'][3], 'test')
        self.assertEqual(by_id['jest'][3], 'test')

    def test_maven_text_rule_requires_a_token_boundary(self):
        text = '<artifactId>hapi-fhir-base</artifactId><artifactId>spring-boot-starter</artifactId>'
        hits = technical.parse_text_dependencies(text, 'maven')
        ids = {hit[0] for hit in hits}
        self.assertIn('hapi-fhir', ids)
        self.assertIn('spring-boot', ids)

    def test_text_rule_does_not_match_substrings(self):
        hits = technical.parse_text_dependencies('not-hapi-fhirish', 'maven')
        self.assertFalse(any(hit[0] == 'hapi-fhir' for hit in hits))


if __name__ == '__main__':
    unittest.main()
