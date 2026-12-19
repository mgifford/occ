"""Fixture-driven tests for repository identity, observations and HTTP states."""
import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

from evidence.aggregation import merge_health_item  # noqa: E402
from evidence.github import GitHubClient  # noqa: E402
from evidence.http import (  # noqa: E402
    ConditionalCache, classify_status, request_json, request_partial_json,
)
from evidence.observations import (  # noqa: E402
    COLLECTION_ERROR, MEASURED, NOT_FOUND, PENDING, RATE_LIMITED, merge_observation, presence,
)
from evidence.repositories import (  # noqa: E402
    parse_github_repository, repository_source,
)

FIXTURES = ROOT / 'tests' / 'evidence' / 'fixtures' / 'github' / 'apache-kafka'


def fixture(name):
    return json.loads((FIXTURES / name).read_text())


class FakeHeaders(dict):
    pass


class FakeResponse:
    def __init__(self, status, data=None, headers=None, raw=None):
        self.status = status
        self._body = raw if raw is not None else json.dumps(data or {}).encode()
        self.headers = FakeHeaders(headers or {})

    def read(self):
        return self._body

    def getcode(self):
        return self.status

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class RouteOpener:
    """Serve fixture responses by URL fragment, with optional queued responses."""

    def __init__(self, routes):
        self.routes = routes
        self.calls = []

    def __call__(self, request, timeout):
        url = request.full_url
        self.calls.append(url)
        for fragment, response in self.routes.items():
            if fragment in url:
                if callable(response):
                    return response(url)
                if isinstance(response, list):
                    return response.pop(0)
                return response
        return FakeResponse(404, {'message': 'not found'})


def kafka_opener():
    return RouteOpener({
        '/pulls/201/reviews': FakeResponse(200, fixture('reviews-201.json')),
        '/pulls/202/reviews': FakeResponse(200, fixture('reviews-202.json')),
        '/pulls': FakeResponse(200, fixture('pulls.json')),
        '/issues/101/comments': FakeResponse(200, fixture('comments-101.json')),
        '/issues/102/comments': FakeResponse(200, fixture('comments-102.json')),
        '/issues': FakeResponse(200, fixture('issues.json')),
        '/stats/participation': FakeResponse(200, fixture('participation.json')),
        '/stats/contributors': FakeResponse(200, fixture('contributors-stats.json')),
        '/contributors': FakeResponse(200, fixture('contributors.json'),
                                      {'Link': '<https://api.github.com/x?page=3>; rel="last"'}),
        '/commits': FakeResponse(200, fixture('commits.json')),
        '/releases': FakeResponse(200, fixture('releases.json')),
        '/languages': FakeResponse(200, fixture('languages.json')),
        '/contents/.github': FakeResponse(404, {'message': 'not found'}),
        '/contents': FakeResponse(200, fixture('contents-root.json')),
        '/repos/apache/kafka': FakeResponse(200, fixture('repository.json')),
    })


class RepositoryIdentityTests(unittest.TestCase):
    def test_accepts_normal_forms(self):
        expected = {
            'https://github.com/apache/kafka': 'apache/kafka',
            'https://github.com/apache/kafka/': 'apache/kafka',
            'https://github.com/apache/kafka.git': 'apache/kafka',
            'https://github.com/apache/kafka?tab=readme': 'apache/kafka',
            'https://github.com/apache/kafka#readme': 'apache/kafka',
            'https://github.com/apache/kafka/tree/trunk/clients': 'apache/kafka',
            'https://github.com/apache/kafka/blob/main/README.md#L1': 'apache/kafka',
            'https://www.github.com/Apache/Kafka': 'Apache/Kafka',
        }
        for raw, full_name in expected.items():
            with self.subTest(raw=raw):
                parsed = parse_github_repository(raw)
                self.assertIsNotNone(parsed)
                self.assertEqual(parsed['full_name'], full_name)
                self.assertEqual(parsed['id'], 'github:' + full_name.lower())

    def test_rejects_non_repository_urls(self):
        for raw in [
            'http://github.com/apache/kafka',
            'https://github.com/apache',
            'https://github.com/orgs/apache',
            'https://user:pass@github.com/apache/kafka',
            'https://github.com:443/apache/kafka',
            'https://gitlab.com/apache/kafka',
            'not a url',
            '',
        ]:
            with self.subTest(raw=raw):
                self.assertIsNone(parse_github_repository(raw))

    def test_source_states(self):
        identity, state = repository_source({'repositories': [{'url': 'https://github.com/apache/kafka'}]})
        self.assertEqual((identity['full_name'], state), ('apache/kafka', 'github'))
        self.assertEqual(repository_source({'repositories': [{'url': 'https://gitlab.com/a/b'}]}),
                         (None, 'unsupported-forge'))
        self.assertEqual(repository_source({'repositories': [{'url': 'https://github.com/orgs/apache'}]}),
                         (None, 'invalid-url'))
        self.assertEqual(repository_source({'repositories': []}), (None, 'no-source'))


class ObservationTests(unittest.TestCase):
    def test_measured_zero_and_false_are_values(self):
        zero = {'value': 0, 'state': MEASURED, 'observed_at': '2026-12-01T00:00:00Z',
                'repository_id': 'github:apache/kafka'}
        false = {'value': False, 'state': MEASURED, 'observed_at': '2026-12-01T00:00:00Z',
                 'repository_id': 'github:apache/kafka'}
        self.assertEqual(merge_observation(zero, {'state': RATE_LIMITED})['value'], 0)
        self.assertIs(merge_observation(false, {'state': RATE_LIMITED})['value'], False)

    def test_failure_retains_previous_value(self):
        previous = {'value': 42, 'state': MEASURED, 'observed_at': '2026-12-01T00:00:00Z',
                    'repository_id': 'github:apache/kafka'}
        incoming = {'value': None, 'state': RATE_LIMITED, 'observed_at': None}
        merged = merge_observation(previous, incoming, as_of='2026-12-08')
        self.assertEqual(merged['value'], 42)
        self.assertEqual(merged['last_attempt']['state'], RATE_LIMITED)
        self.assertIn(merged['freshness'], {'current', 'stale'})

    def test_partial_observation_is_retained_on_failure(self):
        previous = {'value': {'sampled_commits': 100, 'capped': True},
                    'state': 'partial', 'observed_at': '2026-12-08',
                    'repository_id': 'github:apache/kafka'}
        merged = merge_observation(previous, {'state': RATE_LIMITED})
        self.assertEqual(merged['state'], 'partial')
        self.assertEqual(merged['value']['sampled_commits'], 100)

    def test_identity_change_invalidates_previous(self):
        previous = {'value': 42, 'state': MEASURED, 'observed_at': '2026-12-01T00:00:00Z',
                    'repository_id': 'github:old/name'}
        incoming = {'value': None, 'state': COLLECTION_ERROR,
                    'repository_id': 'github:new/name'}
        merged = merge_observation(previous, incoming)
        self.assertEqual(merged['state'], COLLECTION_ERROR)
        self.assertIsNone(merged.get('value'))

    def test_presence_distinguishes_failure_from_absence(self):
        self.assertFalse(presence({'state': NOT_FOUND, 'value': None}))
        self.assertIsNone(presence({'state': COLLECTION_ERROR, 'value': None}))
        self.assertTrue(presence({'state': MEASURED, 'value': ['ACCESSIBILITY.md']}))


class HttpTests(unittest.TestCase):
    def test_status_classification(self):
        self.assertEqual(classify_status(202)[0], PENDING)
        self.assertEqual(classify_status(404)[0], NOT_FOUND)
        self.assertEqual(classify_status(403)[0], 'permission-denied')
        self.assertEqual(classify_status(403, {'X-RateLimit-Remaining': '0'})[0], RATE_LIMITED)
        self.assertEqual(classify_status(429)[0], RATE_LIMITED)
        self.assertEqual(classify_status(500)[0], COLLECTION_ERROR)
        self.assertEqual(classify_status(422)[0], COLLECTION_ERROR)

    def test_retry_on_rate_limit(self):
        sleeps = []
        opener = RouteOpener({'/x': [FakeResponse(429, {'message': 'slow down'}),
                                     FakeResponse(200, {'ok': True})]})
        result = request_json('https://api.github.com/x', opener=opener, sleep=sleeps.append,
                              jitter=lambda: 0)
        self.assertEqual(result.state, MEASURED)
        self.assertEqual(result.data, {'ok': True})
        self.assertEqual(len(sleeps), 1)

    def test_pending_is_not_empty(self):
        opener = RouteOpener({'/stats': FakeResponse(202, {'message': 'computing'})})
        result = request_json('https://api.github.com/stats', opener=opener)
        self.assertEqual(result.state, PENDING)
        self.assertIsNone(result.data)

    def test_partial_pagination_is_labelled(self):
        opener = RouteOpener({'/list': FakeResponse(200, [{'id': 1}])})
        result = request_partial_json('https://api.github.com/list', opener=opener)
        self.assertEqual(result.state, 'partial')
        self.assertEqual(result.error_code, 'collection-cap')

    def test_conditional_cache(self):
        cache = ConditionalCache()
        opener = RouteOpener({'/cached': [FakeResponse(200, {'v': 1}, {'ETag': 'abc'}),
                                          FakeResponse(304)]})
        first = request_json('https://api.github.com/cached', opener=opener, cache=cache)
        second = request_json('https://api.github.com/cached', opener=opener, cache=cache)
        self.assertEqual(first.data, {'v': 1})
        self.assertEqual(second.state, 'cached')
        self.assertEqual(second.data, {'v': 1})
        self.assertIsNotNone(second.as_observation('GET cache').observed_at)


class KafkaFixtureTests(unittest.TestCase):
    def setUp(self):
        self.identity, state = repository_source({'repositories': [{'url': 'https://github.com/apache/kafka'}]})
        self.assertEqual(state, 'github')
        self.client = GitHubClient(opener=kafka_opener(), cache=ConditionalCache(),
                                   jitter=lambda: 0)

    def test_request_count_counts_issued_requests(self):
        before = self.client.request_count
        self.client.repository(self.identity)
        self.assertGreater(self.client.request_count, before)

    def test_repository_and_release_channels(self):
        repository = self.client.repository(self.identity)
        self.assertEqual(repository['state'], MEASURED)
        self.assertEqual(repository['value']['default_branch'], 'trunk')
        releases = self.client.releases(self.identity, as_of='2026-12-08')
        self.assertEqual(releases['state'], MEASURED)
        self.assertEqual(releases['value']['downloads'], 0)
        self.assertEqual(releases['value']['assets'], 0)
        self.assertEqual(releases['value']['count_12m'], 1)
        commits = self.client.commits_since(self.identity, '2025-12-08')
        self.assertEqual(commits['value']['sampled_commits'], 1)
        self.assertFalse(commits['value']['capped'])
        self.assertEqual(commits['value']['active_weeks_sampled'], 1)
        participation = self.client.participation(self.identity)
        self.assertEqual(participation['value']['commits_12m'], 8)
        self.assertEqual(participation['value']['active_weeks'], 2)
        contributors = self.client.contributor_stats(self.identity, as_of='2026-12-08')
        self.assertEqual(contributors['value']['contributors_with_commits'], 2)
        self.assertEqual(contributors['value']['total_commits'], 20)
        self.assertEqual(contributors['value']['top_contributor_share'], 0.6)
        pulls = self.client.pull_sample(self.identity, '2025-12-08', sample=10)
        self.assertEqual(pulls['value']['sampled'], 2)
        self.assertEqual(pulls['value']['reviewed'], 1)
        self.assertEqual(pulls['value']['reviewed_proportion'], 0.5)
        self.assertEqual(pulls['value']['median_first_review_hours'], 2)
        issues = self.client.issues_sample(self.identity, '2025-12-08', sample=10)
        self.assertEqual(issues['value']['sampled'], 2)
        self.assertEqual(issues['value']['responded'], 1)
        self.assertEqual(issues['value']['unanswered'], 1)
        self.assertEqual(issues['value']['median_first_response_hours'], 5)
        self.assertEqual(issues['value']['response_proportion'], 0.5)
        self.assertEqual(issues['value']['bots_excluded'], 2)

    def test_pending_statistics_retry_uses_the_clock(self):
        opener = RouteOpener({'/stats/contributors': [FakeResponse(202, {}),
                                                       FakeResponse(200, [])]})
        client = GitHubClient(opener=opener, cache=ConditionalCache(), sleep=lambda seconds: None)
        result = client.contributor_stats(self.identity)
        self.assertEqual(result['state'], MEASURED)
        self.assertEqual(len(opener.calls), 2)

    def test_contributors_and_languages(self):
        contributors = self.client.contributors(self.identity)
        self.assertEqual(contributors['value'], 3)
        languages = self.client.languages(self.identity)
        self.assertEqual(languages['value']['total'], 116200000)
        self.assertIn('Java', languages['value']['bytes'])

    def test_root_and_missing_github_directory(self):
        root, dot = self.client.root_and_github_files(self.identity)
        self.assertIn('README.md', root['value'])
        self.assertEqual(dot['state'], NOT_FOUND)
        self.assertEqual(presence(dot), False)

    def test_root_failure_is_not_an_empty_directory(self):
        opener = RouteOpener({'/contents': FakeResponse(500, {'message': 'boom'}),
                              '/repos/apache/kafka': FakeResponse(200, fixture('repository.json'))})
        client = GitHubClient(opener=opener, cache=ConditionalCache(), jitter=lambda: 0)
        root = client.contents(self.identity)
        self.assertEqual(root['state'], COLLECTION_ERROR)
        self.assertIsNone(root['value'])
        self.assertIsNone(presence(root))


class RetentionTests(unittest.TestCase):
    def test_health_item_is_retained_when_refresh_fails(self):
        previous = {'software_id': 'apache-kafka', 'score': 80, 'metrics': {'contributors': 1829},
                    'checked_at': '2026-12-05'}
        incoming = {'software_id': 'apache-kafka', 'score': None, 'metrics': {},
                    'checked_at': '2026-12-08', 'reason': 'rate-limited'}
        merged = merge_health_item(previous, incoming, as_of='2026-12-08')
        self.assertEqual(merged['score'], 80)
        self.assertEqual(merged['metrics']['contributors'], 1829)
        self.assertEqual(merged['last_attempt']['reason'], 'rate-limited')


if __name__ == '__main__':
    unittest.main()
