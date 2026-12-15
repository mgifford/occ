"""Regression tests for research provenance validation and publication."""
import unittest

from tools.knowledge import public_research
from tools.validate_catalogue import validate_research_records


def base_record(**overrides):
    record = {
        'id': 'fixture-record',
        'title': 'A synthetic research source',
        'authors': 'Example and Colleague',
        'organization': 'Example Journal',
        'methodology': 'Qualitative study',
        'geography': 'Example country',
        'published': '2024',
        'url': 'https://example.org/source',
        'findings': ['A finding stated by the synthetic source.'],
        'limitations': ['A stated limitation.'],
        'counterevidence': ['A stated qualification.'],
        'occ_relevance': ['An OCC implication.'],
        'review_status': 'proposed',
        'retrieval': 'abstract-only',
        'verified_at': '2026-12-15',
        'review_note': 'Abstract read; scope and limits recorded.',
        'assisted_by': [{'tool': 'Example tool', 'model': 'example-model',
                         'role': 'drafting', 'at': '2026-12-15'}],
    }
    record.update(overrides)
    return record


def validate(records):
    return validate_research_records(records, set(), set(), set())


class ResearchValidationTests(unittest.TestCase):
    def test_blocked_source_without_verified_date_is_valid(self):
        record = base_record(retrieval='blocked', verified_at=None,
                             review_note='Source not accessible; no verified date recorded.')
        errors, warnings = validate([record])
        self.assertEqual(errors, [])
        self.assertTrue(any('unread source' in w for w in warnings))

    def test_abstract_only_source_needs_verified_date(self):
        record = base_record(retrieval='abstract-only', verified_at=None)
        errors, _ = validate([record])
        self.assertTrue(any('needs verified_at' in e for e in errors))

    def test_fully_retrieved_but_unapproved_is_valid(self):
        record = base_record(retrieval='read', verified_at='2026-12-15',
                             review_status='proposed', review_note='Full text read; interpretation not approved.')
        errors, warnings = validate([record])
        self.assertEqual(errors, [])
        self.assertFalse(any('reviewed_without' in w for w in warnings))

    def test_approved_record_with_reviewer_provenance_is_valid(self):
        record = base_record(retrieval='read', review_status='reviewed',
                             reviewed_by='Named reviewer', doi='10.1000/example',
                             review_note='Source read and interpretation reviewed.')
        errors, _ = validate([record])
        self.assertEqual(errors, [])

    def test_approved_record_needs_reviewer_and_identifier(self):
        record = base_record(retrieval='read', review_status='reviewed')
        errors, _ = validate([record])
        joined = ' '.join(errors)
        self.assertIn('reviewed without reviewed_by', joined)
        self.assertIn('reviewed without an identifier', joined)

    def test_reviewed_record_cannot_have_unread_source(self):
        record = base_record(retrieval='blocked', verified_at=None, review_status='reviewed',
                             reviewed_by='Named reviewer', doi='10.1000/example')
        errors, _ = validate([record])
        self.assertTrue(any('unread source' in e for e in errors))

    def test_quantitative_claim_with_unread_source_is_advisory(self):
        record = base_record(retrieval='blocked', verified_at=None,
                             quantitative=['65% of a synthetic sample.'],
                             review_note='Source not accessible.')
        errors, warnings = validate([record])
        self.assertEqual(errors, [])
        self.assertTrue(any('quantitative claims' in w for w in warnings))

    def test_percentage_in_proposed_review_note_is_a_validation_error(self):
        record = base_record(review_note='The deleted figure was 65%.')
        errors, _ = validate([record])
        self.assertTrue(any('review_note contains a percentage claim' in e for e in errors))

    def test_duplicate_source_identifiers_are_rejected(self):
        first = base_record(id='first', doi='10.1000/example')
        second = base_record(id='second', doi='10.1000/example', url='https://example.org/other')
        errors, _ = validate([first, second])
        self.assertTrue(any('duplicate doi' in e for e in errors))

    def test_invalid_doi_and_date_formats_are_rejected(self):
        record = base_record(doi='not-a-doi', published='last year', verified_at='yesterday')
        errors, _ = validate([record])
        joined = ' '.join(errors)
        self.assertIn('bad doi', joined)
        self.assertIn('published is not a year/date', joined)
        self.assertIn('verified_at is not an ISO date', joined)

    def test_advisory_warnings_for_methodology_and_causal_language(self):
        record = base_record(
            methodology='Policy framework, international standard and review',
            findings=['This proves that the intervention always works.'],
        )
        errors, warnings = validate([record])
        self.assertEqual(errors, [])
        self.assertTrue(any('methodology may describe more than the single cited source' in w for w in warnings))
        self.assertTrue(any('potentially overconfident causal language' in w for w in warnings))

    def test_generated_representation_keeps_qualifications_and_withholds_figures(self):
        record = base_record(
            review_status='proposed',
            quantitative=['65% of respondents.'],
            limitations=['A limitation that must survive generation.'],
            counterevidence=['A qualification that must survive generation.'],
            review_note='Verification note that explains what was checked.',
        )
        generated = public_research(record)
        self.assertNotIn('quantitative', generated)
        self.assertEqual(generated['limitations'], record['limitations'])
        self.assertEqual(generated['counterevidence'], record['counterevidence'])
        self.assertEqual(generated['review_note'], record['review_note'])
        self.assertEqual(generated['retrieval'], record['retrieval'])
        self.assertEqual(generated['verified_at'], record['verified_at'])

    def test_reviewed_generated_record_keeps_figures(self):
        record = base_record(review_status='reviewed', reviewed_by='Named reviewer',
                             doi='10.1000/example', quantitative=['65% of respondents.'])
        generated = public_research(record)
        self.assertEqual(generated['quantitative'], record['quantitative'])


if __name__ == '__main__':
    unittest.main()
