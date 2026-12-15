import json
import unittest
from pathlib import Path

from tools.evidence.observations import STATES

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data'
API = ROOT / 'api'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


class PublishedContractTests(unittest.TestCase):
    def test_technical_collection_reconciles(self):
        technical = load(DATA / 'software-technical.json')
        status = load(API / 'collection-status.json')
        items = technical['items']
        measured = [x for x in items if x['coverage']['state'] != 'not-measured']
        software = load(DATA / 'software.json')
        software_items = software['items'] if isinstance(software, dict) else software
        self.assertEqual(len(items), len(software_items))
        dataset = status['datasets']['software_technical']
        self.assertEqual(dataset['items'], len(items))
        self.assertEqual(dataset['measured_or_partial'], len(measured))
        self.assertEqual(dataset['not_measured'], len(items) - len(measured))

    def test_every_technical_software_id_is_in_the_catalogue(self):
        catalogue = load(DATA / 'catalogue.json')
        ids = {x['id'] for x in catalogue['software']}
        for item in load(DATA / 'software-technical.json')['items']:
            self.assertIn(item['software_id'], ids)

    def test_technologies_index_resolves_to_catalogue_records(self):
        catalogue = load(DATA / 'catalogue.json')
        ids = {x['id'] for x in catalogue['software']}
        index = load(API / 'technologies.json')
        self.assertTrue(index['technologies'])
        for technology in index['technologies']:
            self.assertTrue(technology['software_ids'])
            self.assertTrue(set(technology['software_ids']).issubset(ids))

    def test_health_observation_states_are_known(self):
        for item in load(DATA / 'software-health.json')['items']:
            for metric, observation in (item.get('observations') or {}).items():
                self.assertIn(observation.get('state'), STATES, f'{item["software_id"]} {metric}')

    def test_worker_card_matches_advertised_tool_set(self):
        card = load(ROOT / '.well-known' / 'mcp.json')
        names = {tool['name'] for tool in card['tools']}
        self.assertEqual(len(names), 20)
        for name in ('get_technical_profile', 'list_technologies',
                     'find_software_by_technology', 'compare_software',
                     'get_collection_status', 'get_transition'):
            self.assertIn(name, names)

    def test_local_entrypoint_reuses_the_shared_contract(self):
        # The local server used to be an independent Python implementation, which drifted
        # from the deployed Worker (13 tools vs 19). It is now a launcher for one shared
        # JavaScript service; assert the delegation exists and that the shared contract
        # still exposes the technical tools, so the drift cannot return silently.
        entrypoint = (ROOT / 'tools' / 'occ_mcp.py').read_text(encoding='utf-8')
        self.assertIn("occ_mcp_host.mjs", entrypoint)
        service = (ROOT / 'workers' / 'occ-mcp' / 'src' / 'service.js').read_text(encoding='utf-8')
        for name in ('get_technical_profile', 'list_technologies',
                     'find_software_by_technology', 'compare_software',
                     'get_collection_status'):
            self.assertIn(f"name: '{name}'", service)

    def test_openapi_lists_technical_and_collection_endpoints(self):
        paths = load(API / 'openapi.json')['paths']
        for path in ('/api/software-technical.json', '/api/technologies.json',
                     '/api/collection-status.json'):
            self.assertIn(path, paths)

    def test_schema_files_are_objects(self):
        for path in (ROOT / 'schemas').glob('*.json'):
            self.assertIsInstance(load(path), dict, path.name)

    def test_v2_preview_has_no_composite_score(self):
        preview = load(API / 'community-health-v2-preview.json')
        self.assertEqual(preview['status'], 'preview-not-scored')
        self.assertEqual(preview['methodology_version'], '2.0-draft')
        software = load(DATA / 'software.json')
        software_items = software['items'] if isinstance(software, dict) else software
        self.assertEqual(len(preview['items']), len(software_items))
        for item in preview['items']:
            self.assertNotIn('score', item)
            self.assertIn('dimensions', item)

    def test_collection_status_does_not_claim_a_quality_assessment(self):
        status = load(API / 'collection-status.json')
        self.assertIn('Not a quality, security or conformance assessment', status['note'])


if __name__ == '__main__':
    unittest.main()
