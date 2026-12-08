"""Integration tests for health_snapshot.collect using a fake GitHub client."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import health_snapshot  # noqa: E402
from evidence.github import observation_dict  # noqa: E402

KAFKA = next(x for x in json.loads((ROOT / 'data' / 'software.json').read_text())
             if x['id'] == 'apache-kafka')


def obs(value, state='measured', key='x'):
    return observation_dict(value, state, f'https://api.example/{key}',
                            f'GET {key}', observed_at='2026-12-08',
                            attempted_at='2026-12-08', http_status=200)


class FakeClient:
    def __init__(self, contributors=None, root=None, dot=None):
        self.contributors_value = contributors if contributors is not None else 3
        self.root = root if root is not None else ['README.md', 'docs', '.github']
        self.dot = dot if dot is not None else ['SECURITY.md']
        self.repository_failure = False

    def repository(self, identity):
        if self.repository_failure:
            return obs(None, 'collection-error', 'repo')
        return obs({'default_branch': 'trunk', 'archived': False,
                    'stargazers_count': 34411, 'forks_count': 16793,
                    'homepage': 'https://kafka.apache.org/',
                    'license': {'spdx_id': 'Apache-2.0'}}, key='repo')

    def contributors(self, identity):
        if isinstance(self.contributors_value, dict):
            return self.contributors_value
        return obs(self.contributors_value, key='contributors')

    def latest_commit(self, identity):
        return obs('2026-12-04T23:56:46Z', key='commit')

    def community_profile(self, identity):
        return obs('https://github.com/apache/.github/blob/main/CODE_OF_CONDUCT.md', key='coc')

    def releases(self, identity, as_of=None):
        return obs({'downloads': 0, 'assets': 0, 'releases': 1, 'count_12m': 0}, key='releases')

    def commits_since(self, identity, since, cap=100):
        return obs({'sampled_commits': 1, 'capped': False, 'active_weeks_sampled': 1, 'latest': '2026-12-08'}, key='commits')

    def participation(self, identity):
        return obs({'commits_12m': 12, 'active_weeks': 4, 'weeks': 52}, key='participation')

    def contributor_stats(self, identity, as_of=None):
        return obs({'contributors_with_commits': 2, 'total_commits': 20,
                    'top_contributor_share': 0.6, 'concentration_hhi': 0.52, 'weeks': 52}, key='contributors_stats')

    def pull_sample(self, identity, since, sample=10):
        return obs({'sampled': 5, 'reviewed': 3, 'reviewed_proportion': 0.6,
                    'median_first_review_hours': 20, 'merged': 2, 'merged_proportion': 0.4,
                    'review_errors': 0, 'bots_excluded': 1, 'capped': False,
                    'window_start': since}, key='pulls')

    def issues_sample(self, identity, since, sample=10):
        return obs({'sampled': 10, 'responded': 7, 'unanswered': 3, 'response_proportion': 0.7,
                    'median_first_response_hours': 12.5, 'closed': 5, 'closure_proportion': 0.5,
                    'bots_excluded': 2, 'comment_errors': 0, 'capped': False,
                    'window_start': since}, key='issues')

    def root_and_github_files(self, identity):
        root = self.root if isinstance(self.root, dict) else obs(self.root, key='root')
        dot = self.dot if isinstance(self.dot, dict) else obs(self.dot, key='dot')
        return root, dot


class HealthCollectTests(unittest.TestCase):
    def setUp(self):
        self.original = health_snapshot.CLIENT
        health_snapshot.CLIENT = FakeClient()

    def tearDown(self):
        health_snapshot.CLIENT = self.original

    def test_issue_sampling_metrics_without_external_tracker(self):
        software = copy.deepcopy(KAFKA)
        software.pop('issue_tracker', None)
        entry = health_snapshot.collect(software, '2026-12-08')
        self.assertEqual(entry['metrics']['issue_closure_rate'], 0.5)
        self.assertEqual(entry['metrics']['median_response_hours'], 12.5)
        self.assertEqual(entry['metrics']['issue_response_proportion'], 0.7)
        self.assertEqual(entry['observations']['issues']['state'], 'measured')
        self.assertEqual(entry['metrics']['pr_review_proportion'], 0.6)
        self.assertEqual(entry['metrics']['median_review_hours'], 20)
        self.assertEqual(entry['metrics']['pr_merge_proportion'], 0.4)

    def test_external_tracker_is_not_measured(self):
        entry = health_snapshot.collect(KAFKA, '2026-12-08')
        self.assertIsNone(entry['metrics']['issue_closure_rate'])
        self.assertEqual(entry['observations']['issue_tracker']['state'], 'not-measured')
        self.assertNotIn('issues', entry['observations'])

    def test_retry_and_stale_filters(self):
        self.assertTrue(health_snapshot.needs_retry({'score': None, 'reason': 'metadata-unavailable'}))
        self.assertFalse(health_snapshot.needs_retry({'score': None, 'reason': 'archived'}))
        self.assertFalse(health_snapshot.needs_retry({'score': None, 'reason': 'no-public-repository'}))
        self.assertTrue(health_snapshot.is_stale({'score': 80, 'checked_at': '2020-01-01'}))
        self.assertFalse(health_snapshot.is_stale({'score': 80, 'checked_at': '2026-12-08'}))

    def test_success_writes_observations_and_keeps_metrics(self):
        entry = health_snapshot.collect(KAFKA, '2026-12-08')
        self.assertEqual(entry['metrics']['contributors'], 3)
        self.assertEqual(entry['metrics']['release_downloads'], 0)
        self.assertEqual(entry['metrics']['has_accessibility'], False)
        self.assertEqual(entry['metrics']['has_security'], True)
        self.assertTrue(entry['metrics']['has_docs'])
        self.assertIn('repository', entry['observations'])
        self.assertIn('root_contents', entry['observations'])
        self.assertEqual(entry['repository_id'], 'github:apache/kafka')

    def test_failed_root_is_not_reported_as_missing_file(self):
        health_snapshot.CLIENT = FakeClient(
            root=obs(None, 'collection-error', 'root'),
            dot=obs([], 'not-found', 'dot'))
        entry = health_snapshot.collect(KAFKA, '2026-12-08')
        self.assertIsNone(entry['metrics']['has_accessibility'])
        self.assertIsNone(entry['metrics']['has_security'])
        self.assertIsNone(entry['metrics']['has_docs'])

    def test_previous_observation_survives_contributor_failure(self):
        previous = health_snapshot.collect(KAFKA, '2026-12-08')
        health_snapshot.CLIENT = FakeClient(
            contributors=obs(None, 'rate-limited', 'contributors'))
        entry = health_snapshot.collect(KAFKA, '2026-12-09', previous)
        self.assertEqual(entry['metrics']['contributors'], 3)
        self.assertEqual(entry['observations']['contributors']['state'], 'measured')
        self.assertEqual(entry['observations']['contributors']['last_attempt']['state'], 'rate-limited')

    def test_legacy_previous_item_is_retained_when_metadata_fails(self):
        previous = {'software_id': 'apache-kafka', 'repo': 'apache/kafka',
                    'score': 80, 'metrics': {'contributors': 1829},
                    'checked_at': '2026-12-05'}
        health_snapshot.CLIENT = FakeClient()
        health_snapshot.CLIENT.repository_failure = True
        entry = health_snapshot.collect(KAFKA, '2026-12-08', previous)
        self.assertEqual(entry['score'], 80)
        self.assertEqual(entry['metrics']['contributors'], 1829)
        self.assertTrue(entry.get('retained_legacy_metrics'))


if __name__ == '__main__':
    unittest.main()
