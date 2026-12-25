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
        self.assertEqual(len(names), 23)
        for name in ('get_technical_profile', 'list_technologies',
                     'find_software_by_technology', 'compare_software',
                     'get_collection_status', 'get_transition', 'get_governance', 'get_who_dpi_h', 'get_govstack_mapping'):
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

    def test_organizations_and_software_references_are_consistent(self):
        software = load(DATA / 'software.json')
        organizations = load(DATA / 'organizations.json')['items']
        org_ids = {o['id'] for o in organizations}
        software_ids = {s['id'] for s in software}
        referenced = set()
        for s in software:
            for ref in s.get('organizations') or []:
                self.assertIn(ref['organization_id'], org_ids, s['id'])
                referenced.add(ref['organization_id'])
            for rel in s.get('related_software') or []:
                self.assertNotEqual(rel['software_id'], s['id'], s['id'])
                self.assertIn(rel['software_id'], software_ids, s['id'])
        self.assertEqual(referenced, org_ids, 'organization records without a software reference')

    def test_every_organization_has_evidence_and_no_automatic_review(self):
        for o in load(DATA / 'organizations.json')['items']:
            self.assertTrue(o.get('description'), o['id'])
            self.assertTrue(o.get('evidence'), o['id'])
            self.assertIn(o['review']['status'], {'pending', 'reviewed'})
            if o['review']['status'] == 'reviewed':
                self.assertTrue(o['review'].get('reviewed_by'), o['id'])

    def test_maturity_is_not_reviewed_without_a_reviewed_record(self):
        for s in load(DATA / 'software.json'):
            maturity = s.get('maturity') or {}
            if maturity.get('assessment_status') == 'reviewed':
                self.assertEqual(s['review']['status'], 'reviewed', s['id'])

    def test_source_available_software_never_claims_sustainable_shared_infrastructure(self):
        for s in load(DATA / 'software.json'):
            if s.get('licensing', {}).get('classification') == 'source-available':
                self.assertNotEqual((s.get('maturity') or {}).get('stage'), 'sustainable-shared-infrastructure', s['id'])

    def test_organization_and_technology_edges_have_reverse_edges(self):
        edges = load(API / 'related.json')['edges']
        keys = {(e['from'], e['type'], e['to']) for e in edges}
        for kind, reverse in (
            ('software.originated_by', 'organization.originates'),
            ('software.maintained_by', 'organization.maintains'),
            ('software.implements_standard', 'standard.implemented_by'),
            ('software.uses_language', 'language.used_by_software'),
            ('software.has_capability', 'capability.used_by_software'),
            ('pattern.candidate_software', 'software.candidate_for_pattern'),
        ):
            matches = [e for e in edges if e['type'] == kind]
            self.assertTrue(matches, f'no {kind} edges')
            for edge in matches[:5]:
                self.assertIn((edge['to'], reverse, edge['from']), keys, f'missing reverse for {kind}')


if __name__ == '__main__':
    unittest.main()
