"""Regression cases for the WHO DPI-H alignment records."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from who_dpi_h import validate_adjudication, validate_alignment  # noqa: E402


def _load(name):
    return json.loads((ROOT / 'data' / name).read_text())


class WhoDpiHValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.components = _load('who-dpi-h.json')
        cls.goals = _load('who-dpi-h-goals.json')
        cls.review = _load('who-dpi-h-review.json')
        cls.sources = _load('who-dpi-h-sources.json')
        cls.adjudication = _load('who-dpi-h-adjudication.json')
        cls.blocks = _load('blocks.json')
        cls.requirements = _load('requirements.json')['items']
        cls.journey_ids = {j['id'] for j in _load('journeys.json')['items']}
        cls.research_ids = {q['id'] for q in _load('research-programme.json')['questions']}
        cls.gap_ids = {g['id'] for g in _load('gaps.json')['items']}
        cls.catalogue = _load('catalogue.json')

    def check(self):
        return validate_alignment(self.components, self.goals, self.review, self.sources,
                                   self.blocks, self.requirements, self.journey_ids,
                                   self.research_ids, self.gap_ids, self.catalogue)

    def test_draft_v1_0_has_seven_goals_twelve_components_two_layers(self):
        self.assertEqual(self.check(), [])
        self.assertEqual(len(self.goals['goals']), 7)
        self.assertEqual(len(self.components), 12)
        self.assertEqual(len({c['layer'] for c in self.components}), 2)

    def test_missing_source_edition_is_rejected(self):
        broken = copy.deepcopy(self.components)
        broken[0]['source'].pop('edition')
        errors = validate_alignment(broken, self.goals, self.review, self.sources,
                                    self.blocks, self.requirements, self.journey_ids,
                                    self.research_ids, self.gap_ids)
        self.assertTrue(any('missing source edition' in e for e in errors))
        goals = copy.deepcopy(self.goals)
        goals.pop('source_edition')
        errors = validate_alignment(self.components, goals, self.review, self.sources,
                                    self.blocks, self.requirements, self.journey_ids,
                                    self.research_ids, self.gap_ids)
        self.assertTrue(any('missing source edition' in e for e in errors))

    def test_unknown_ids_are_rejected(self):
        goals = copy.deepcopy(self.goals)
        goals['goals'][0]['components'].append('not-a-component')
        goals['goals'][0]['journey_ids'].append('not-a-journey')
        errors = validate_alignment(self.components, goals, self.review, self.sources,
                                    self.blocks, self.requirements, self.journey_ids,
                                    self.research_ids, self.gap_ids)
        self.assertTrue(any('unknown component' in e for e in errors))
        self.assertTrue(any('unknown journey' in e for e in errors))

    def test_duplicate_relationship_is_rejected(self):
        review = copy.deepcopy(self.review)
        review['items'][0]['relationships'].append(copy.deepcopy(review['items'][0]['relationships'][0]))
        errors = validate_alignment(self.components, self.goals, review, self.sources,
                                    self.blocks, self.requirements, self.journey_ids,
                                    self.research_ids, self.gap_ids)
        self.assertTrue(any('duplicate relationship' in e for e in errors))

    def test_wrongly_verified_claim_is_rejected(self):
        components = copy.deepcopy(self.components)
        components[0]['mapping_status'] = 'reviewed'
        errors = validate_alignment(components, self.goals, self.review, self.sources,
                                    self.blocks, self.requirements, self.journey_ids,
                                    self.research_ids, self.gap_ids)
        self.assertTrue(any('reviewed claim needs' in e for e in errors))
        review = copy.deepcopy(self.review)
        review['items'][0]['reviewer_status'] = 'reviewed'
        errors = validate_alignment(self.components, self.goals, review, self.sources,
                                    self.blocks, self.requirements, self.journey_ids,
                                    self.research_ids, self.gap_ids)
        self.assertTrue(any('needs a named reviewer' in e for e in errors))

    def test_stale_export_is_rejected(self):
        catalogue = copy.deepcopy(self.catalogue)
        catalogue['who_goals'] = catalogue['who_goals'][:-1]
        errors = validate_alignment(self.components, self.goals, self.review, self.sources,
                                    self.blocks, self.requirements, self.journey_ids,
                                    self.research_ids, self.gap_ids, catalogue)
        self.assertTrue(any('stale' in e for e in errors))

    def test_later_edition_may_change_counts_and_document_them(self):
        goals = copy.deepcopy(self.goals)
        goals['source_edition'] = 'WHO/ITU DPI-H Draft V1.1 (synthetic test)'
        goals['expected_counts']['goals'] = 8
        extra = copy.deepcopy(goals['goals'][-1])
        extra['id'] = 'G8'
        extra['title'] = 'Synthetic later-edition goal'
        goals['goals'].append(extra)
        errors = validate_alignment(self.components, goals, self.review, self.sources,
                                    self.blocks, self.requirements, self.journey_ids,
                                    self.research_ids, self.gap_ids)
        self.assertEqual(errors, [])
        # Still reject a later edition whose stated counts no longer match its records.
        goals['expected_counts']['goals'] = 7
        errors = validate_alignment(self.components, goals, self.review, self.sources,
                                    self.blocks, self.requirements, self.journey_ids,
                                    self.research_ids, self.gap_ids)
        self.assertTrue(any('expected goals' in e for e in errors))


    def test_attribution_source_was_removed(self):
        self.assertNotIn('openehr-ceo-announcement', [s['id'] for s in self.sources['sources']])

    def test_requirement_rows_cover_three_components_without_claiming_review(self):
        from collections import Counter
        rows = self.review['functional_requirement_reviews']
        counts = Counter(r['component_id'] for r in rows)
        self.assertEqual(counts, {'lifelong-health-record': 21, 'terminology-service': 25,
                                  'logical-information-model-repository': 17})
        self.assertEqual(len(rows), 63)
        self.assertTrue(all(r['reviewer_status'] == 'not-reviewed' for r in rows))
        self.assertTrue(all(r['reviewer'] is None and r['reviewed_on'] is None for r in rows))
        self.assertTrue(all(not r['evidence'] for r in rows))
        self.assertTrue(all(not r['occ_requirement_ids'] for r in rows if r['relationship'] == 'unmapped'))
        self.assertTrue(all(r['occ_requirement_ids'] for r in rows if r['relationship'] != 'unmapped'))

    def test_unmapped_row_cannot_claim_a_requirement_and_reviewed_row_needs_evidence(self):
        review = copy.deepcopy(self.review)
        row = next(r for r in review['functional_requirement_reviews'] if r['relationship'] == 'unmapped')
        row['occ_requirement_ids'] = ['OCC-LHR-R001']
        errors = validate_alignment(self.components, self.goals, review, self.sources,
                                    self.blocks, self.requirements, self.journey_ids,
                                    self.research_ids, self.gap_ids)
        self.assertTrue(any('unmapped row' in e for e in errors))
        review = copy.deepcopy(self.review)
        review['functional_requirement_reviews'][0]['reviewer_status'] = 'reviewed'
        errors = validate_alignment(self.components, self.goals, review, self.sources,
                                    self.blocks, self.requirements, self.journey_ids,
                                    self.research_ids, self.gap_ids)
        self.assertTrue(any('reviewed row needs' in e for e in errors))

    def test_stale_functional_requirement_export_is_rejected(self):
        catalogue = copy.deepcopy(self.catalogue)
        catalogue['who_review']['functional_requirement_reviews'] = catalogue['who_review']['functional_requirement_reviews'][:-1]
        errors = validate_alignment(self.components, self.goals, self.review, self.sources,
                                    self.blocks, self.requirements, self.journey_ids,
                                    self.research_ids, self.gap_ids, catalogue)
        self.assertTrue(any('functional requirement rows are stale' in e for e in errors))


    def test_coverage_decisions_are_proposed_and_link_unmapped_rows(self):
        decisions = self.adjudication['decisions']
        self.assertEqual(len(decisions), 6)
        self.assertTrue(all(d['state'] == 'proposed' for d in decisions))
        self.assertTrue(all(d['reviewer'] is None and d['decided_on'] is None for d in decisions))
        linked = [rid for d in decisions for rid in d['requirement_review_ids']]
        self.assertEqual(len(linked), 15)
        self.assertEqual(len(set(linked)), 15)
        rows = {r['id']: r for r in self.review['functional_requirement_reviews']}
        for d in decisions:
            for rid in d['requirement_review_ids']:
                self.assertEqual(rows[rid]['relationship'], 'unmapped')
                self.assertEqual(rows[rid]['adjudication_id'], d['id'])
            self.assertIn(d['proposed_requirement_id'], {r['id'] for r in self.requirements})
        errors = validate_adjudication(self.adjudication, self.review, self.requirements,
                                       self.components, self.catalogue)
        self.assertEqual(errors, [])

    def test_requirement_derived_from_traces_coverage_rows_bidirectionally(self):
        traced = {
            d['proposed_requirement_id']: set(d['requirement_review_ids'])
            for d in self.adjudication['decisions']
            if d['outcome'] == 'add-requirement'
        }
        reqs = {r['id']: r for r in self.requirements}
        actual = {rid: set(reqs[rid].get('derived_from', [])) for rid in traced}
        self.assertEqual(actual, traced)
        self.assertEqual(len(set().union(*actual.values())), 15)
        self.assertEqual(validate_adjudication(self.adjudication, self.review, self.requirements,
                                               self.components, self.catalogue), [])

    def test_requirement_derived_from_must_be_known_rows_and_match_decision(self):
        requirements = copy.deepcopy(self.requirements)
        target = next(r for r in requirements if r['id'] == 'OCC-LHR-R006')
        target['derived_from'].append('OCC-WHO-AC-LHR-FR99')
        errors = validate_alignment(self.components, self.goals, self.review, self.sources,
                                    self.blocks, requirements, self.journey_ids,
                                    self.research_ids, self.gap_ids)
        self.assertTrue(any('unknown derived_from WHO review row' in e for e in errors))

        requirements = copy.deepcopy(self.requirements)
        target = next(r for r in requirements if r['id'] == 'OCC-LHR-R006')
        target['derived_from'] = []
        errors = validate_adjudication(self.adjudication, self.review, requirements, self.components)
        self.assertTrue(any('derived_from is missing' in e for e in errors))

        requirements = copy.deepcopy(self.requirements)
        target = next(r for r in requirements if r['id'] == 'OCC-LHR-R006')
        target['derived_from'].append('OCC-WHO-AC-LHR-FR04')
        errors = validate_adjudication(self.adjudication, self.review, requirements, self.components)
        self.assertTrue(any('is not linked to this decision' in e for e in errors))

    def test_accepted_decision_needs_reviewer_and_date(self):
        adjudication = copy.deepcopy(self.adjudication)
        adjudication['decisions'][0]['state'] = 'accepted'
        errors = validate_adjudication(adjudication, self.review, self.requirements, self.components)
        self.assertTrue(any('decided state needs reviewer' in e for e in errors))

    def test_stale_adjudication_export_is_rejected(self):
        catalogue = copy.deepcopy(self.catalogue)
        catalogue['who_adjudication']['decisions'] = catalogue['who_adjudication']['decisions'][:-1]
        errors = validate_adjudication(self.adjudication, self.review, self.requirements,
                                       self.components, catalogue)
        self.assertTrue(any('who_adjudication is stale' in e for e in errors))


class WhoDpiHPage(unittest.TestCase):
    def test_generated_page_has_required_anchors_and_sections(self):
        page = (ROOT / 'who-dpi-h.html').read_text()
        self.assertIn('<h1>From reference architecture to implementation</h1>', page)
        for anchor in ['origins', 'goals', 'components', 'implementation-choices', 'federation',
                       'governance', 'accessibility', 'assurance', 'migration', 'gaps', 'research',
                       'corrections', 'sources']:
            self.assertRegex(page, r'id=["\']?' + anchor + r'["\'\s>]')
        self.assertEqual(page.count('id="goal-G'), 7)
        self.assertEqual(page.count('class="card" id="who-'), 12)
        self.assertIn('who-dpi-h-alignment.svg', page)
        self.assertIn('BreadcrumbList', page)
        self.assertNotIn('Jordi', page)
        self.assertNotIn('CEO of openEHR', page)
        self.assertIn('a core architect of the WHO’s DPI-H initiative', page)
        self.assertIn('id="coverage-decisions"', page)
        self.assertEqual(page.count('id="adjudication-OCC-WHO-ADJ-'), 6)
        self.assertIn('WHO/ITU', page)
        self.assertNotIn('WHO endorsement is claimed', page)

    def test_homepage_links_the_alignment_and_states_independence(self):
        index = (ROOT / 'index.html').read_text()
        self.assertIn('href="who-dpi-h.html"', index)
        self.assertIn('explores how the World Health Organization and International Telecommunication Union', index)
        self.assertIn('OCC is an independent proposal.', index)
        self.assertNotIn('Jordi', index)
        self.assertNotIn('CEO of openEHR', index)


if __name__ == '__main__':
    unittest.main()
