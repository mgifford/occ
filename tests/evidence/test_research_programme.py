"""Integrity and publication-boundary checks for the integrated research programme."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


class ResearchProgrammeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.programme = load('data/research-programme.json')
        cls.questions = {q['id']: q for q in cls.programme['questions']}
        cls.publications = {p['id']: p for p in cls.programme['publications']}
        cls.references = {r['id']: r for r in cls.programme['references']}
        cls.methods = {m['id']: m for m in cls.programme['methods']}
        cls.blocks = {b['id'] for b in load('data/blocks.json')}
        cls.gaps = {g['id'] for g in load('data/gaps.json')['items']}
        cls.requirements = {r['id'] for r in load('data/requirements.json')['items']}
        cls.software = {s['id'] for s in load('data/software.json')}
        cls.journeys = {j['id'] for j in load('data/journeys.json')['items']}
        cls.research = {r['id'] for r in load('data/research.json')['items']}
        cls.governance = load('data/governance.json')

    def test_expected_counts_and_proposed_status(self):
        self.assertEqual(len(self.questions), 20)
        self.assertEqual(len(self.publications), 6)
        self.assertEqual(len(self.references), 53)
        self.assertEqual(len(self.methods), 3)
        self.assertEqual(self.programme['status'], 'proposed')
        self.assertTrue(all(q['status'] == 'proposed' for q in self.questions.values()))
        self.assertTrue(all(q['reviewed_by'] is None for q in self.questions.values()))
        self.assertTrue(all(p['status'] == 'proposed' for p in self.publications.values()))
        self.assertTrue(all(p['reviewed_by'] is None for p in self.publications.values()))
        self.assertTrue(all(not p['authors'] for p in self.publications.values()))

    def test_question_links_resolve(self):
        question_ids = set(self.questions)
        publication_ids = set(self.publications)
        reference_ids = set(self.references)
        for q in self.questions.values():
            for bid in q['blocks']:
                self.assertIn(bid, self.blocks, (q['id'], bid))
            for gid in q['gaps']:
                self.assertIn(gid, self.gaps, (q['id'], gid))
            for rid in q['requirements']:
                self.assertIn(rid, self.requirements, (q['id'], rid))
            for jid in q['journeys']:
                self.assertIn(jid, self.journeys, (q['id'], jid))
            for sid in q['software']:
                self.assertIn(sid, self.software, (q['id'], sid))
            for pid in q['working_paper_ids']:
                self.assertIn(pid, publication_ids, (q['id'], pid))
            for rid in q['reference_ids']:
                self.assertIn(rid, reference_ids, (q['id'], rid))
            for rid in q['governance_questions']:
                self.assertIn(rid, {x['id'] for x in self.governance['research_questions']}, (q['id'], rid))
            for rid in q['standard_reference_ids']:
                self.assertIn(rid, reference_ids, (q['id'], rid))

    def test_reference_mapping_and_existing_research_links(self):
        handles = [r['archive_id'] for r in self.references.values()]
        self.assertEqual(handles, [f'S{i:02d}' for i in range(1, 54)])
        self.assertEqual(sorted(self.references), [f'OCC-REF-{i:03d}' for i in range(1, 54)])
        for ref in self.references.values():
            self.assertRegex(ref['url'], r'^https?://')
            if ref['existing_research_id']:
                self.assertIn(ref['existing_research_id'], self.research, ref['id'])
            self.assertIn(ref['review_status'], {'proposed', 'reviewed'})

    def test_only_two_working_papers_are_published(self):
        published = sorted(p['id'] for p in self.publications.values() if p['publication_status'] == 'published')
        self.assertEqual(published, ['OCC-WP-03', 'OCC-WP-06'])
        stubs = sorted(p['id'] for p in self.publications.values() if p['stub'])
        self.assertEqual(stubs, ['OCC-WP-01', 'OCC-WP-02', 'OCC-WP-04', 'OCC-WP-05'])
        for pid in stubs:
            self.assertEqual(self.publications[pid]['publication_status'], 'not-published')
            self.assertTrue(self.publications[pid]['stub_reason'])
        for pid in published:
            self.assertFalse(self.publications[pid]['stub'])
            self.assertIsNone(self.publications[pid]['stub_reason'])
        for pid in published:
            pub = self.publications[pid]
            self.assertTrue(pub['path'])
            path = ROOT / pub['path']
            self.assertTrue(path.exists(), pub['path'])
            text = path.read_text(encoding='utf-8')
            self.assertIn('OCC integration note', text)
            self.assertIn('not a peer-reviewed result', text)
            self.assertNotRegex(text, r'\[S[0-9]{2}\]|- S[0-9]{2}:', f'{pub["path"]} still contains archive-handle citations')
            self.assertNotIn('visuals/', text)
        for pid, pub in self.publications.items():
            if pid not in published:
                self.assertIsNone(pub['path'])
                self.assertEqual(pub['publication_status'], 'not-published')

    def test_methods_exist_and_are_proposed(self):
        for method in self.methods.values():
            path = ROOT / method['path']
            self.assertTrue(path.exists(), method['path'])
            text = path.read_text(encoding='utf-8')
            self.assertIn('proposed', text.lower())

    def test_source_package_provenance_is_recorded(self):
        self.assertEqual(self.programme['source_package'], 'occ-research-package-2026-12-16')
        self.assertEqual(len(self.programme['source_package_sha256']), 64)
        self.assertEqual(len(self.programme['source_observation_commit']), 40)
        self.assertIn('no named accountable reviewer', self.programme['note'].lower())

    def test_authorization_experiment_is_linked_not_duplicated(self):
        experiment = self.governance['experiment']
        self.assertEqual(experiment['protocol_id'], 'OCC-AUTH-01')
        self.assertIn('OCC-RQ-P01', experiment['research_question_ids'])
        self.assertIn('synthetic-authorization-continuity-experiment', [q for q in self.questions['OCC-RQ-P01']['experiment_ids']])
        self.assertIn('OCC-AUTH-01', self.questions['OCC-RQ-P01']['protocol_ids'])

    def test_no_restricted_or_patient_data_markers(self):
        serialized = json.dumps(self.programme).lower()
        self.assertNotIn('bangkok statement', serialized)
        self.assertNotIn('patient record', serialized)
        self.assertNotIn('client_secret', serialized)
        self.assertNotIn('access_token_value', serialized)

    def test_pending_elements_are_tracked(self):
        pending = {x['id']: x for x in self.programme['pending_elements']}
        for key in ('source-figures', 'claims-review-queue', 'crosswalk-tables',
                    'aeo-answer-evaluation', 'install-prompt-and-acceptance'):
            self.assertIn(key, pending)
            self.assertTrue(pending[key]['description'])
            self.assertTrue(pending[key]['status'])
            self.assertTrue(pending[key]['next_step'])

    def test_visual_counts_are_not_presented_as_current(self):
        for pub in self.publications.values():
            self.assertIn('figures_integrated', pub)
            self.assertEqual(pub['figures_integrated'], [])
        note = self.programme['reconciliation_note'].lower()
        self.assertIn('figures', note)
        self.assertIn('unintegrated', note)

    def test_questions_are_falsifiable_and_methods_not_missing(self):
        for q in self.questions.values():
            self.assertTrue(q['question'].strip())
            self.assertTrue((q['hypothesis_or_tension'] or '').strip())
            self.assertTrue((q['method'] or '').strip())
            self.assertTrue((q['measure_and_disconfirm'] or '').strip())


if __name__ == '__main__':
    unittest.main()
