"""Negative and positive tests for the software maturity/lifecycle validator."""
import unittest

from tools.validate_catalogue import maturity_errors


def record(**overrides):
    base = {
        'id': 'example',
        'licensing': {'classification': 'open-source'},
        'review': {'status': 'pending', 'limitations': ['not reviewed']},
        'maturity': {
            'stage': 'organizational-experimentation',
            'assessment_status': 'provisional',
            'assessed_at': '2026-12-15',
            'methodology_version': '1.0',
            'rationale': 'Documented prototype with organizational support.',
            'evidence_ids': ['https://example.test/source'],
            'limitations': ['No independent deployment verified.'],
            'advancement_opportunities': ['Publish a roadmap.'],
        },
        'lifecycle': {'status': 'active', 'assessed_at': '2026-12-15'},
        'aliases': ['Example'],
    }
    base.update(overrides)
    return base


class MaturityValidationTests(unittest.TestCase):
    def test_complete_provisional_record_is_valid(self):
        self.assertEqual(maturity_errors(record()), [])

    def test_no_maturity_or_lifecycle_is_valid(self):
        self.assertEqual(maturity_errors({'id': 'example', 'licensing': {}}), [])

    def test_stage_five_requires_open_source(self):
        source_available = record(licensing={'classification': 'source-available'})
        source_available['maturity']['stage'] = 'sustainable-shared-infrastructure'
        problems = maturity_errors(source_available)
        self.assertTrue(any('requires open-source licensing' in p for p in problems), problems)
        self.assertEqual(problems, [p for p in problems if 'sustainable-shared-infrastructure' in p])

    def test_stage_four_is_allowed_for_source_available(self):
        rec = record(licensing={'classification': 'source-available'})
        rec['maturity']['stage'] = 'established-production-software'
        self.assertEqual(maturity_errors(rec), [])

    def test_reviewed_status_requires_reviewed_record(self):
        rec = record()
        rec['maturity']['assessment_status'] = 'reviewed'
        problems = maturity_errors(rec)
        self.assertTrue(any('reviewed maturity requires a reviewed record' in p for p in problems), problems)

    def test_reviewed_maturity_is_valid_on_a_reviewed_record(self):
        rec = record(review={'status': 'reviewed', 'limitations': []})
        rec['maturity']['assessment_status'] = 'reviewed'
        self.assertEqual(maturity_errors(rec), [])

    def test_provisional_requires_rationale_limits_and_evidence(self):
        rec = record()
        rec['maturity'].update({'rationale': '', 'limitations': [], 'advancement_opportunities': [],
                                'evidence_ids': []})
        problems = maturity_errors(rec)
        joined = ' '.join(problems)
        self.assertIn('without rationale', joined)
        self.assertIn('without limitations', joined)
        self.assertIn('without advancement_opportunities', joined)
        self.assertIn('needs evidence_ids', joined)

    def test_bad_stage_and_status_are_rejected(self):
        rec = record()
        rec['maturity']['stage'] = 'production-ready'
        rec['maturity']['assessment_status'] = 'probably-fine'
        joined = ' '.join(maturity_errors(rec))
        self.assertIn('bad maturity stage', joined)
        self.assertIn('bad maturity assessment_status', joined)

    def test_bad_lifecycle_and_alias_types_are_rejected(self):
        rec = record(lifecycle={'status': 'abandoned'}, aliases=['', 'ok'])
        joined = ' '.join(maturity_errors(rec))
        self.assertIn('bad lifecycle status', joined)
        self.assertIn('aliases must be non-empty strings', joined)

    def test_unknown_maturity_is_not_automatically_promoted(self):
        rec = record()
        rec['maturity']['stage'] = 'not-assessed'
        rec['maturity']['assessment_status'] = 'not-assessed'
        self.assertEqual(maturity_errors(rec), [])


class PublishedMaturityDataTests(unittest.TestCase):
    def test_high_community_health_does_not_imply_maturity(self):
        # A record may be scored by Community Health without any maturity assessment.
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parents[2]
        software = json.loads((root / 'data' / 'software.json').read_text())
        health = json.loads((root / 'data' / 'software-health.json').read_text())['items']
        scored = {h['software_id'] for h in health if h.get('score') is not None}
        unassessed_scored = [s['id'] for s in software if s['id'] in scored and 'maturity' not in s]
        self.assertTrue(unassessed_scored, 'expected scored records without a maturity assessment')

    def test_source_available_is_never_labelled_open_source(self):
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parents[2]
        for s in json.loads((root / 'data' / 'software.json').read_text()):
            if s.get('licensing', {}).get('classification') == 'source-available':
                self.assertNotEqual(s.get('maturity', {}).get('stage'), 'sustainable-shared-infrastructure')


if __name__ == '__main__':
    unittest.main()
