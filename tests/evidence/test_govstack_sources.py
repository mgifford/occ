"""Offline regression tests for the GovStack source register."""
import copy
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

from govstack_sources import validate_govstack_sources  # noqa: E402


def _load(name):
    return json.loads((ROOT / 'data' / name).read_text())


class GovStackSourceRegisterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = _load('govstack-sources.json')
        cls.blocks = _load('blocks.json')

    def validate(self, document=None):
        return validate_govstack_sources(document or self.document, self.blocks)

    def test_current_register_is_valid_and_has_three_previews(self):
        self.assertEqual(self.validate(), [])
        self.assertEqual(len(self.document['sources']), 3)
        self.assertEqual(
            {s['declared_version']['value'] for s in self.document['sources']},
            {'1.0-draft.1', '2.0-draft', '0.6-draft'},
        )
        self.assertTrue(all(s['publication_status'] == 'draft-preview'
                            for s in self.document['sources']))

    def test_wallet_preview_links_to_the_existing_wallet_block(self):
        wallet = next(s for s in self.document['sources'] if s['specification'] == 'wallet')
        self.assertEqual(wallet['block_id'], 'govstack-wallet')
        self.assertEqual(
            next(b for b in self.blocks if b['id'] == 'govstack-wallet')['origin'], 'govstack')

    def test_a_missing_published_page_is_recorded_as_null(self):
        framework = next(s for s in self.document['sources']
                         if s['specification'] == 'specification-framework')
        self.assertIsNone(framework['canonical_url'])
        self.assertIn('no published page found', (ROOT / 'building-blocks.html').read_text())
        for field, value in (('canonical_url', ''), ('preview_url', None)):
            document = copy.deepcopy(self.document)
            document['sources'][0][field] = value
            errors = self.validate(document)
            self.assertTrue(any(f'invalid {field}' in e for e in errors), errors)

    def test_short_snapshot_is_a_prefix_of_the_full_digest(self):
        for source in self.document['sources']:
            self.assertTrue(source['snapshot_sha256'].startswith(source['snapshot_id']))
            self.assertTrue(
                source['immutable_commit']['value'].startswith(source['displayed_revision']))

    def test_duplicate_local_key_is_rejected(self):
        document = copy.deepcopy(self.document)
        duplicate = copy.deepcopy(document['sources'][0])
        duplicate['specification'] = 'another-specification'
        document['sources'].append(duplicate)
        errors = self.validate(document)
        self.assertTrue(any('duplicate local key' in e for e in errors), errors)

    def test_duplicate_specification_channel_revision_key_is_rejected(self):
        document = copy.deepcopy(self.document)
        duplicate = copy.deepcopy(document['sources'][0])
        duplicate['id'] = 'govstack-framework-duplicate-key'
        document['sources'].append(duplicate)
        errors = self.validate(document)
        self.assertTrue(any('duplicate specification/channel/revision key' in e for e in errors), errors)

    def test_missing_block_source_is_rejected(self):
        document = copy.deepcopy(self.document)
        document['sources'][1]['block_id'] = 'govstack-missing-block'
        errors = self.validate(document)
        self.assertTrue(any('not a known block' in e for e in errors), errors)

    def test_record_missing_a_required_source_field_is_rejected(self):
        document = copy.deepcopy(self.document)
        document['sources'][0].pop('canonical_url')
        errors = self.validate(document)
        self.assertTrue(any('missing required field canonical_url' in e for e in errors), errors)

    def test_malformed_revision_is_rejected(self):
        document = copy.deepcopy(self.document)
        document['sources'][0]['displayed_revision'] = 'not-a-commit'
        errors = self.validate(document)
        self.assertTrue(any('malformed displayed_revision' in e for e in errors), errors)

    def test_revision_that_does_not_match_the_commit_is_rejected(self):
        document = copy.deepcopy(self.document)
        document['sources'][0]['displayed_revision'] = 'deadbeef'
        errors = self.validate(document)
        self.assertTrue(any('immutable_commit does not begin with displayed_revision' in e
                            for e in errors), errors)

    def test_draft_masquerading_as_published_is_rejected(self):
        document = copy.deepcopy(self.document)
        source = next(s for s in document['sources'] if s['specification'] == 'wallet')
        source['channel'] = 'published-site'
        source['publication_status'] = 'published'
        errors = self.validate(document)
        self.assertTrue(any('draft declared_version cannot masquerade as published' in e
                            for e in errors), errors)

    def test_valid_unversioned_published_page_is_accepted(self):
        document = copy.deepcopy(self.document)
        source = next(s for s in document['sources'] if s['specification'] == 'wallet')
        source['channel'] = 'published-site'
        source['publication_status'] = 'published'
        source['declared_version'] = {
            'state': 'explicitly-absent',
            'note': 'Synthetic test: the published page states no version.'
        }
        self.assertEqual(self.validate(document), [])

    def test_validation_needs_no_network(self):
        with mock.patch('urllib.request.urlopen', side_effect=AssertionError('network call')):
            self.assertEqual(self.validate(), [])
        self.assertEqual(validate_govstack_sources(self.document, self.blocks), [])


if __name__ == '__main__':
    unittest.main()
