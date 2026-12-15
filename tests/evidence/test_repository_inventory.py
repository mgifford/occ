"""Consistency tests for the generated repository and component inventory."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class RepositoryInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / 'data' / 'software-repositories.json').read_text())

    def test_counts_and_unique_ids(self):
        software = json.loads((ROOT / 'data' / 'software.json').read_text())
        self.assertEqual(self.data['counts']['software'], len(software))
        self.assertEqual(self.data['counts']['components'], 10)
        self.assertEqual(self.data['counts']['unresolved'], 0)
        ids = [repo['id'] for repo in self.data['repositories']]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_reference_resolves(self):
        ids = {repo['id'] for repo in self.data['repositories']}
        for software in self.data['software']:
            for repo in software['repositories']:
                self.assertIn(repo['repository_id'], ids)
            for component in software['components']:
                for repo_id in component['repositories']:
                    self.assertIn(repo_id, ids)

    def test_grouped_ohs_components_are_separate(self):
        software = {x['software_id']: x for x in self.data['software']}
        foundations = software['ohs-fhir-foundations']
        player = software['ohs-player']
        self.assertEqual(len(foundations['components']), 6)
        self.assertEqual(foundations['repositories'], [])
        self.assertEqual(len(player['components']), 4)
        self.assertEqual(len(player['repositories']), 4)
        for component in foundations['components'] + player['components']:
            self.assertEqual(component['assessment_state'], 'not-measured')

    def test_multi_repository_roles(self):
        software = {x['software_id']: x for x in self.data['software']}
        ocl = software['open-concept-lab']
        self.assertEqual(len(ocl['repositories']), 5)
        self.assertEqual(ocl['repositories'][0]['role'], 'core')
        self.assertTrue(ocl['repositories'][0]['primary'])
        roles = {repo['role'] for repo in ocl['repositories']}
        self.assertIn('frontend', roles)
        self.assertIn('integration', roles)


if __name__ == '__main__':
    unittest.main()
