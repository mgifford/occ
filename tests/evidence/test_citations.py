import unittest

from tools.check_citations import (
    author_matches, check, compare, fetch_pubmed, journal_matches, title_score,
)
from tools.evidence.http import HttpResult


RECORD = {
    'id': 'treatment-burden',
    'title': 'Assessing the Burden of Treatment',
    'authors': 'Spencer-Bonilla, Quiñones and Montori',
    'organization': 'Journal of General Internal Medicine',
    'published': '2017',
    'doi': '10.1007/s11606-017-4117-8',
    'pmid': '28699060',
}

PUBMED = {
    '28699060': {
        'title': 'Assessing the Burden of Treatment.',
        'journal': 'J Gen Intern Med',
        'pubdate': '2017 Oct',
        'authors': ['Spencer-Bonilla G', 'Quiñones AR', 'Montori VM'],
        'doi': '10.1007/s11606-017-4117-8',
    }
}


def pubmed_for(meta):
    return lambda ids: {key: value for key, value in meta.items() if key in ids}


class CitationHelpers(unittest.TestCase):
    def test_title_score_tolerates_case_and_punctuation(self):
        self.assertGreater(title_score('Assessing the burden of treatment',
                                       'Assessing the Burden of Treatment.'), 0.9)

    def test_title_score_rejects_a_different_paper(self):
        self.assertLess(title_score('Assessing the Burden of Treatment',
                                    'Cumulative complexity: a functional model'), 0.5)

    def test_journal_accepts_pubmed_abbreviation(self):
        self.assertTrue(journal_matches('Journal of General Internal Medicine', 'J Gen Intern Med'))
        self.assertTrue(journal_matches('Australian Journal of Rural Health', 'Aust J Rural Health'))

    def test_journal_rejects_a_different_journal(self):
        self.assertFalse(journal_matches('Journal of Medical Ethics', 'J Gen Intern Med'))

    def test_first_author_variants(self):
        self.assertTrue(author_matches('Spencer-Bonilla, Quiñones and Montori', ['Spencer-Bonilla G']))
        self.assertTrue(author_matches('Latulipe et al.', ['Latulipe C']))
        self.assertFalse(author_matches('Shippee, Shah, May and Mair', ['Spencer-Bonilla G']))

    def test_compare_reports_year_and_author(self):
        record = dict(RECORD, published='2018', authors='Shippee et al.')
        problems = compare(record, {
            'title': 'Assessing the Burden of Treatment.', 'journal': 'J Gen Intern Med',
            'year': '2017 Oct', 'authors': ['Spencer-Bonilla G'],
            'doi': '10.1007/s11606-017-4117-8'})
        joined = ' '.join(problems)
        self.assertIn('first author', joined)
        self.assertIn('year', joined)


class CitationCheck(unittest.TestCase):
    def test_matching_record_is_ok(self):
        report = check([RECORD], pubmed=pubmed_for(PUBMED), pmc=lambda ids: {}, crossref=lambda doi: None)
        self.assertEqual(report[0]['status'], 'ok')
        self.assertIn('pubmed', report[0]['checked'])

    def test_wrong_author_is_a_mismatch(self):
        report = check([dict(RECORD, authors='Shippee et al.')],
                       pubmed=pubmed_for(PUBMED), pmc=lambda ids: {}, crossref=lambda doi: None)
        self.assertEqual(report[0]['status'], 'mismatch')
        self.assertTrue(report[0]['problems'])

    def test_missing_metadata_is_unverified_not_a_mismatch(self):
        report = check([RECORD], pubmed=lambda ids: {}, pmc=lambda ids: {}, crossref=lambda doi: None)
        self.assertEqual(report[0]['status'], 'unverified')

    def test_records_without_identifiers_are_ignored(self):
        report = check([dict(RECORD, pmid=None, doi=None)],
                       pubmed=pubmed_for(PUBMED), pmc=lambda ids: {}, crossref=lambda doi: None)
        self.assertEqual(report, [])

    def test_pubmed_ids_are_batched(self):
        calls = []

        def request(url):
            ids = url.split('id=')[1].split(',')
            calls.append(ids)
            return HttpResult(url, 'measured', 200, {}, {
                'result': {'uids': ids, **{i: {'title': f't {i}', 'source': 'J', 'pubdate': '2020',
                                               'authors': [{'name': 'A B'}], 'articleids': []}
                                          for i in ids}}})

        ids = [str(n) for n in range(250)]
        meta = fetch_pubmed(ids, request=request)
        self.assertEqual([len(call) for call in calls], [100, 100, 50])
        self.assertEqual(len(meta), 250)


if __name__ == '__main__':
    unittest.main()
