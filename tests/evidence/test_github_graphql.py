"""Tests for the opt-in GitHub GraphQL snapshot pilot."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

from evidence.github import GitHubClient  # noqa: E402
from evidence.http import request_json  # noqa: E402
from evidence.github_graphql import (GitHubGraphQLClient, SNAPSHOT_QUERY,
                                     error_fields, normalize_snapshot)  # noqa: E402

IDENTITY = {'owner': 'apache', 'name': 'kafka', 'full_name': 'apache/kafka',
            'id': 'github:apache/kafka'}
PAYLOAD = {'data': {'repository': {
    'stargazerCount': 34411, 'forkCount': 16793, 'isArchived': False,
    'homepageUrl': 'https://kafka.apache.org/', 'pushedAt': '2026-12-04T00:00:00Z',
    'licenseInfo': {'spdxId': 'Apache-2.0'},
    'defaultBranchRef': {'name': 'trunk', 'target': {
        'committedDate': '2026-12-04T23:56:46Z', 'history': {'totalCount': 1234}}},
    'releases': {'totalCount': 2, 'nodes': [
        {'tagName': 'v1', 'publishedAt': '2026-11-01T00:00:00Z',
         'releaseAssets': {'nodes': [{'downloadCount': 5}, {'downloadCount': 7}]}},
        {'tagName': 'v0', 'publishedAt': '2025-01-01T00:00:00Z',
         'releaseAssets': {'nodes': []}},
    ]},
    'root': {'entries': [{'name': 'README.md'}, {'name': 'docs'}]},
    'dotGithub': {'entries': [{'name': 'SECURITY.md'}]},
}}}


class GraphQLSnapshotTests(unittest.TestCase):
    def test_normalizes_the_fields_occ_consumes(self):
        out = normalize_snapshot(PAYLOAD, '2025-12-07T00:00:00Z', as_of='2026-12-07')
        self.assertEqual(out['repository']['value']['stargazers_count'], 34411)
        self.assertEqual(out['repository']['value']['default_branch'], 'trunk')
        self.assertEqual(out['repository']['value']['license']['spdx_id'], 'Apache-2.0')
        self.assertEqual(out['latest_commit']['value'], '2026-12-04T23:56:46Z')
        self.assertEqual(out['releases']['value']['downloads'], 12)
        self.assertEqual(out['releases']['value']['assets'], 2)
        self.assertEqual(out['releases']['value']['count_12m'], 1)
        self.assertEqual(out['root_contents']['value'], ['README.md', 'docs'])
        self.assertEqual(out['github_contents']['value'], ['SECURITY.md'])

    def test_an_error_path_drops_only_that_field(self):
        payload = {'data': PAYLOAD['data'], 'errors': [
            {'message': 'timeout', 'path': ['repository', 'releases']}]}
        self.assertEqual(error_fields(payload), {'releases'})
        out = normalize_snapshot(payload, '2025-12-07T00:00:00Z', as_of='2026-12-07')
        self.assertIn('repository', out)
        self.assertNotIn('releases', out)

    def test_missing_github_directory_is_measured_empty_not_failed(self):
        payload = {'data': {'repository': {**PAYLOAD['data']['repository'], 'dotGithub': None}}}
        out = normalize_snapshot(payload, '2025-12-07T00:00:00Z', as_of='2026-12-07')
        self.assertEqual(out['github_contents']['value'], [])

    def test_query_uses_no_search_and_includes_download_counts(self):
        self.assertNotIn('search(', SNAPSHOT_QUERY)
        self.assertIn('releaseAssets', SNAPSHOT_QUERY)
        self.assertIn('committedDate', SNAPSHOT_QUERY)

    def test_snapshot_is_cached_and_counted_once(self):
        client = GitHubGraphQLClient(token='x', as_of='2026-12-07')
        result = SimpleNamespace(state='measured', data=PAYLOAD)
        with patch('evidence.github_graphql.request_json', return_value=result) as request:
            first = client.repository(IDENTITY)
            second = client.repository(IDENTITY)
        self.assertEqual(first['value']['stargazers_count'], 34411)
        self.assertEqual(second, first)
        self.assertEqual(request.call_count, 1)
        self.assertEqual(client.request_count, 1)

    def test_failed_field_falls_back_to_the_rest_client(self):
        payload = {'data': PAYLOAD['data'], 'errors': [
            {'message': 'timeout', 'path': ['repository', 'releases']}]}
        client = GitHubGraphQLClient(token='x', as_of='2026-12-07')
        with patch('evidence.github_graphql.request_json',
                   return_value=SimpleNamespace(state='measured', data=payload)), \
             patch.object(GitHubClient, 'releases', return_value={'state': 'measured', 'value': 'rest'}) as rest:
            self.assertEqual(client.releases(IDENTITY), {'state': 'measured', 'value': 'rest'})
            self.assertEqual(rest.call_count, 1)

    def test_failed_query_falls_back_to_the_rest_client(self):
        client = GitHubGraphQLClient(token='x', as_of='2026-12-07')
        with patch('evidence.github_graphql.request_json',
                   return_value=SimpleNamespace(state='rate-limited', data=None)), \
             patch.object(GitHubClient, 'repository', return_value={'state': 'measured'}) as rest:
            self.assertEqual(client.repository(IDENTITY), {'state': 'measured'})
            self.assertEqual(rest.call_count, 1)


class _FakeResponse:
    status = 200
    headers = {'Content-Type': 'application/json'}

    def __init__(self, body):
        self._body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self._body

    def getcode(self):
        return self.status


class RequestJsonPostTests(unittest.TestCase):
    def test_request_json_posts_json_body(self):
        import json
        captured = {}

        def opener(request, timeout):
            captured['body'] = json.loads(request.data.decode('utf-8'))
            captured['content_type'] = request.get_header('Content-type')
            return _FakeResponse(json.dumps({'data': {}}).encode('utf-8'))

        result = request_json('https://api.github.com/graphql', method='POST',
                              data={'query': 'query { viewer { login } }'}, opener=opener)
        self.assertEqual(result.state, 'measured')
        self.assertEqual(captured['body']['query'], 'query { viewer { login } }')
        self.assertEqual(captured['content_type'], 'application/json')


if __name__ == '__main__':
    unittest.main()
