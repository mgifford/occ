"""Offline regression tests for the candidate GovStack mapping register."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

from govstack_mappings import (  # noqa: E402
    mapping_ids_for_requirement,
    mapping_ids_for_upstream,
    validate_govstack_mappings,
)

REQUIREMENT = 'OCC-GOVSTACK-WALLET-R001'
SOURCE_KEY = 'govstack-wallet-beta-preview-180a420b'
JOURNEY = 'cross-border-childhood-immunization'


def _load(name):
    return json.loads((ROOT / 'data' / name).read_text())


class GovStackMappingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = _load('govstack-mappings.json')
        cls.sources = _load('govstack-sources.json')
        cls.requirements = _load('requirements.json')['items']
        cls.journeys = _load('journeys.json')['items']
        cls.blocks = _load('blocks.json')

    def validate(self, document=None):
        return validate_govstack_mappings(
            document or self.document, self.sources, self.requirements,
            self.journeys, self.blocks)

    def item(self, mapping_id):
        return next(x for x in self.document['items'] if x['id'] == mapping_id)

    def test_current_register_is_valid_and_covers_all_four_relationships(self):
        self.assertEqual(self.validate(), [])
        self.assertEqual(len(self.document['items']), 11)
        self.assertEqual({x['relationship'] for x in self.document['items']},
                         {'candidate-match', 'partial-coverage', 'occ-addition', 'unresolved'})
        self.assertTrue(all(x['status'] == 'proposed' for x in self.document['items']))
        self.assertTrue(all(x['reviewer_status'] == 'not-reviewed' for x in self.document['items']))
        self.assertTrue(all(x['test_outcome'] == 'not-tested' for x in self.document['items']))

    def test_wording_removed_upstream_is_flagged_everywhere_it_is_cited(self):
        rows = [row for change in self.document['upstream_changes'] for row in change['mappings']]
        affected = {row['mapping_id'] for row in rows}
        self.assertEqual(affected, {x['id'] for x in self.document['items'] if x['id'].startswith('GVM-DOC-')})
        blocks = (ROOT / 'building-blocks.html').read_text()
        self.assertEqual(blocks.count('Removed upstream.</strong>'), len(affected))
        for page in ('adoption.html', 'demo/govstack-procurement/procurement-evidence.md'):
            text = (ROOT / page).read_text()
            self.assertEqual(text.count('GovStack removed the section this row cites'), 2, page)

    def test_an_upstream_change_must_name_a_mapping_of_its_source(self):
        for bad in ('GVM-WALLET-001', 'GVM-DOC-999', 'GVM-DOC-002'):
            document = copy.deepcopy(self.document)
            document['upstream_changes'][0]['mappings'][0]['mapping_id'] = bad
            self.assertTrue(any('upstream change' in e for e in self.validate(document)), bad)

    def test_pilot_rows_keep_the_existing_parent_active_and_proposed(self):
        req = next(r for r in self.requirements if r['id'] == REQUIREMENT)
        before = copy.deepcopy(req)
        self.assertEqual(req['status'], 'proposed')
        self.assertNotIn('derived_from', req)
        for item in self.document['items']:
            if item['source_key'] != SOURCE_KEY:
                continue
            self.assertEqual(item['occ_requirement_id'], REQUIREMENT)
            self.assertEqual(item['occ_obligation'], req['type'])
        self.assertEqual(req, before)

    def test_who_derived_from_traces_are_not_used_for_govstack(self):
        self.assertTrue(any('derived_from' in r for r in self.requirements))
        self.assertFalse(any('derived_from' in x for x in self.requirements
                            if x['id'] == REQUIREMENT))

    def test_lookup_by_occ_and_upstream_returns_the_same_mapping_id(self):
        by_requirement = mapping_ids_for_requirement(self.document, REQUIREMENT)
        by_locator = mapping_ids_for_upstream(self.document, SOURCE_KEY, requirement_id='16')
        self.assertEqual(by_locator, ['GVM-WALLET-001'])
        self.assertIn('GVM-WALLET-001', by_requirement)
        self.assertEqual(
            mapping_ids_for_upstream(self.document, SOURCE_KEY,
                                     working_label='show-credential-and-claims-before-presentation'),
            ['GVM-WALLET-002'])

    def test_many_to_many_is_allowed(self):
        document = copy.deepcopy(self.document)
        second = copy.deepcopy(document['items'][0])
        second['id'] = 'GVM-EXCHANGE-777'
        second['occ_requirement_id'] = 'OCC-EXCHANGE-R004'
        second['check_key'] = 'exchange-selectively-shares-claims'
        document['items'].append(second)
        self.assertEqual(self.validate(document), [])
        self.assertIn('GVM-WALLET-001',
                      mapping_ids_for_upstream(document, SOURCE_KEY, requirement_id='16'))
        self.assertIn('GVM-EXCHANGE-777',
                      mapping_ids_for_upstream(document, SOURCE_KEY, requirement_id='16'))

    def test_dangling_source_is_rejected(self):
        document = copy.deepcopy(self.document)
        document['items'][0]['source_key'] = 'govstack-wallet-missing-source'
        errors = self.validate(document)
        self.assertTrue(any('is not in the source register' in e for e in errors), errors)

    def test_duplicate_mapping_id_is_rejected(self):
        document = copy.deepcopy(self.document)
        document['items'].append(copy.deepcopy(document['items'][0]))
        errors = self.validate(document)
        self.assertTrue(any('duplicate mapping ID' in e for e in errors), errors)

    def test_wrong_module_is_rejected(self):
        document = copy.deepcopy(self.document)
        item = next(x for x in document['items'] if x['id'] == 'GVM-WALLET-001')
        item['module'] = 'core'
        errors = self.validate(document)
        self.assertTrue(any('belongs to verifiable-credentials' in e for e in errors), errors)

    def test_wrong_module_dependency_is_rejected(self):
        document = copy.deepcopy(self.document)
        item = next(x for x in document['items'] if x['id'] == 'GVM-WALLET-005')
        item['module_dependencies'] = []
        errors = self.validate(document)
        self.assertTrue(any('wrong module dependency' in e for e in errors), errors)

    def test_capability_must_match_functionality(self):
        document = copy.deepcopy(self.document)
        item = next(x for x in document['items'] if x['id'] == 'GVM-WALLET-001')
        item['capability'] = 'credential-presentation'
        errors = self.validate(document)
        self.assertTrue(any('is not realised by' in e for e in errors), errors)

    def test_accepted_claim_against_draft_preview_is_rejected(self):
        document = copy.deepcopy(self.document)
        item = next(x for x in document['items'] if x['id'] == 'GVM-WALLET-003')
        item['status'] = 'accepted'
        item['reviewer_status'] = 'reviewed'
        item['reviewer'] = 'Synthetic reviewer'
        item['reviewed_on'] = '2026-12-22'
        errors = self.validate(document)
        self.assertTrue(any('draft preview cannot support an accepted or reviewed claim' in e
                            for e in errors), errors)
        self.assertTrue(any('reviewed mapping cannot rest on a DRAFT upstream requirement' in e
                            for e in errors), errors)

    def test_missing_evidence_reference_is_rejected(self):
        document = copy.deepcopy(self.document)
        document['items'][0]['evidence_refs'].append('docs/this-evidence-does-not-exist.md')
        errors = self.validate(document)
        self.assertTrue(any('evidence reference does not exist' in e for e in errors), errors)

    def test_provisional_blank_id_locator_is_accepted(self):
        item = self.item('GVM-WALLET-002')
        self.assertIsNone(item['upstream_requirement_id'])
        self.assertTrue(item['provisional'])
        self.assertEqual(item['upstream_working_label'], 'show-credential-and-claims-before-presentation')
        self.assertIn('presenting-a-credential.md', item['upstream_locator']['file'])
        self.assertEqual(self.validate(), [])

    def test_blank_id_without_provisional_flag_is_rejected(self):
        document = copy.deepcopy(self.document)
        item = next(x for x in document['items'] if x['id'] == 'GVM-WALLET-002')
        item['provisional'] = False
        errors = self.validate(document)
        self.assertTrue(any('needs a provisional working label' in e for e in errors), errors)

    def test_genuine_gap_needs_a_reason(self):
        item = self.item('GVM-WALLET-005')
        self.assertEqual(item['relationship'], 'unresolved')
        self.assertIsNone(item['upstream_requirement_id'])
        self.assertTrue(item['rationale'].strip())
        document = copy.deepcopy(self.document)
        next(x for x in document['items'] if x['id'] == 'GVM-WALLET-005')['rationale'] = ''
        errors = self.validate(document)
        self.assertTrue(any('missing rationale' in e for e in errors), errors)

    def test_reordering_input_does_not_change_validation_or_lookup(self):
        document = copy.deepcopy(self.document)
        document['items'] = list(reversed(document['items']))
        self.assertEqual(self.validate(document), [])
        self.assertEqual(mapping_ids_for_requirement(document, REQUIREMENT),
                         mapping_ids_for_requirement(self.document, REQUIREMENT))
        self.assertEqual(
            mapping_ids_for_upstream(document, SOURCE_KEY, requirement_id='16'),
            mapping_ids_for_upstream(self.document, SOURCE_KEY, requirement_id='16'))

    def test_supersession_must_be_explicit_and_two_way(self):
        document = copy.deepcopy(self.document)
        old = next(x for x in document['items'] if x['id'] == 'GVM-WALLET-001')
        old['status'] = 'superseded'
        old['superseded_by'] = 'GVM-WALLET-008'
        successor = copy.deepcopy(old)
        successor['id'] = 'GVM-WALLET-008'
        successor['status'] = 'proposed'
        successor.pop('superseded_by', None)
        successor['supersedes'] = ['GVM-WALLET-001']
        document['items'].append(successor)
        self.assertEqual(self.validate(document), [])
        document['items'][-1].pop('supersedes')
        errors = self.validate(document)
        self.assertTrue(any('not two-way' in e for e in errors), errors)

    def test_document_working_label_fixture_is_accepted(self):
        fixture = json.loads(
            (ROOT / 'tests/evidence/fixtures/govstack-mappings/document-working-label.json').read_text())
        document = copy.deepcopy(self.document)
        document['items'].append(fixture)
        self.assertIsNone(fixture['upstream_requirement_id'])
        self.assertTrue(fixture['provisional'])
        self.assertTrue(fixture['upstream_working_label'].startswith('doc-'))
        self.assertEqual(self.validate(document), [])

    def test_document_management_rows_use_a_provisional_label_and_valid_vocabulary(self):
        document = copy.deepcopy(self.document)
        documents = [x for x in document['items'] if x['id'].startswith('GVM-DOC-')]
        self.assertEqual(len(documents), 4)
        for row in documents:
            self.assertIsNone(row['upstream_requirement_id'])
            self.assertTrue(row['provisional'])
            self.assertRegex(row['upstream_working_label'], r'^DOC-[1-9]$')
            self.assertEqual(row['module'], 'records-management')
            self.assertEqual(row['module_dependencies'], ['file-management'])
            self.assertIn(row['upstream_working_label'],
                          {x['label'] for x in document['provisional_working_labels']})
        wrong = copy.deepcopy(document)
        next(x for x in wrong['items'] if x['id'] == 'GVM-DOC-001')['module_dependencies'] = []
        errors = self.validate(wrong)
        self.assertTrue(any('wrong module dependency' in e for e in errors), errors)

    def test_provisional_working_labels_cover_all_nine_document_labels(self):
        rows = self.document['provisional_working_labels']
        self.assertEqual([x['label'] for x in rows], [f'DOC-{n}' for n in range(1, 10)])
        self.assertTrue(all(x['upstream_status'] == 'DRAFT' for x in rows))
        self.assertTrue(all(x['upstream_level'] == 'RECOMMENDED' for x in rows))
        self.assertTrue(all(x['locator']['file'] == 'requirements/issued-documents.md' for x in rows))
        self.assertEqual(
            [x['label'] for x in rows if x['mapping_ids']],
            ['DOC-4', 'DOC-5', 'DOC-6', 'DOC-7'])
        wrong = copy.deepcopy(self.document)
        next(x for x in wrong['items'] if x['id'] == 'GVM-DOC-001')['upstream_working_label'] = 'DOC-9'
        errors = self.validate(wrong)
        self.assertTrue(any('does not list this mapping' in e for e in errors), errors)


if __name__ == '__main__':
    unittest.main()
