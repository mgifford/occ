import unittest

from tools.health_v2 import score_item


def item(**overrides):
    base = {
        'software_id': 'example',
        'metrics': {
            'commits_12m': 1000,
            'active_contributors_12m': 50,
            'top_contributor_share': 0.1,
            'contributor_concentration_hhi': 0.1,
            'issue_closure_rate': 0.8,
            'issue_response_proportion': 0.9,
            'median_response_hours': 24,
            'pr_review_proportion': 0.8,
            'median_review_hours': 24,
            'has_security': True,
            'code_of_conduct': 'https://example.test/coc',
            'has_docs': True,
        },
        'observations': {
            'commits_12m': {'state': 'measured', 'value': {'commits_12m': 1000, 'active_weeks': 52},
                            'source_url': 'https://example.test/commits'},
            'contributor_stats': {'state': 'measured', 'source_url': 'https://example.test/contributors'},
            'issues': {'state': 'measured', 'source_url': 'https://example.test/issues'},
            'pull_requests': {'state': 'measured', 'source_url': 'https://example.test/pulls'},
            'issues': {'state': 'measured', 'source_url': 'https://example.test/issues'},
        },
    }
    base.update(overrides)
    return base


class HealthV2Tests(unittest.TestCase):
    def test_full_evidence_is_provisional(self):
        result = score_item(item())
        self.assertEqual(result['status'], 'provisional')
        self.assertGreaterEqual(result['evidence_coverage'], 0.6)
        self.assertIsNotNone(result['score'])
        self.assertEqual(result['score'], 95.0)
        self.assertEqual(result['band'], 'strong')

    def test_missing_evidence_is_not_zero_filled(self):
        sparse = item(metrics={'has_security': True}, observations={})
        result = score_item(sparse)
        self.assertEqual(result['status'], 'insufficient-evidence')
        self.assertIsNone(result['score'])
        self.assertIsNone(result['band'])
        self.assertLess(result['evidence_coverage'], 0.6)
        missing = [s for s in result['signals'] if not s['measured']]
        self.assertTrue(missing)
        self.assertTrue(all(s['normalized'] is None for s in missing))

    def test_measured_zero_is_a_value(self):
        zero = item(metrics={'commits_12m': 0, 'has_security': True},
                    observations={'commits_12m': {'state': 'measured', 'value': {'active_weeks': 0}}})
        result = score_item(zero)
        commits = next(s for s in result['signals'] if s['id'] == 'commits_12m')
        self.assertTrue(commits['measured'])
        self.assertEqual(commits['normalized'], 0.0)

    def test_partial_evidence_renormalizes_over_measured_dimensions(self):
        partial = item(metrics={
            'has_security': True, 'code_of_conduct': 'x', 'has_docs': True,
            'commits_12m': 1000, 'pr_review_proportion': 1.0, 'median_review_hours': 24,
            'issue_closure_rate': 1.0, 'issue_response_proportion': 1.0,
        }, observations={
            'commits_12m': {'state': 'measured', 'value': {'active_weeks': 52}},
            'pull_requests': {'state': 'measured', 'source_url': 'https://example.test/pulls'},
            'issues': {'state': 'measured', 'source_url': 'https://example.test/issues'},
        })
        result = score_item(partial)
        self.assertEqual(result['status'], 'provisional')
        self.assertEqual(result['dimensions']['activity']['score'], 100.0)
        self.assertIsNone(result['dimensions']['contributors']['score'])
        self.assertIsNotNone(result['score'])

    def test_unmeasured_does_not_add_points(self):
        sparse = item(metrics={'has_security': True, 'code_of_conduct': 'x', 'has_docs': True},
                      observations={})
        result = score_item(sparse)
        self.assertEqual(result['status'], 'insufficient-evidence')
        self.assertNotIn(100.0, [s['normalized'] for s in result['signals'] if not s['measured']])

    def test_hours_thresholds(self):
        fast = score_item(item(metrics={**item()['metrics'], 'median_response_hours': 24,
                                       'median_review_hours': 24}))
        slow = score_item(item(metrics={**item()['metrics'], 'median_response_hours': 168,
                                       'median_review_hours': 168}))
        self.assertEqual(fast['score'], 95.0)
        self.assertLess(slow['score'], 100.0)

    def test_adoption_is_not_a_signal(self):
        result = score_item(item())
        self.assertFalse(any(s['id'] in ('stars', 'forks', 'downloads') for s in result['signals']))


if __name__ == '__main__':
    unittest.main()
