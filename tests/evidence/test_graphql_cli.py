"""Regression test for the --graphql CLI wiring in health_snapshot.main."""
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import health_snapshot  # noqa: E402


class DummyGraphQLClient:
    def __init__(self, token=None, as_of=None):
        self.request_count = 0

    def request(self):
        self.request_count += 1


class GraphQLCliTests(unittest.TestCase):
    def test_graphql_flag_installs_the_client_collect_uses(self):
        installed = {}

        def fake_collect(software, checked, previous=None):
            self.assertIsInstance(health_snapshot.CLIENT, DummyGraphQLClient)
            installed['client'] = health_snapshot.CLIENT
            health_snapshot.CLIENT.request()
            return {'software_id': software['id'], 'repo': 'x/y', 'checked_at': checked,
                    'metrics': {'contributors': 1}, 'score': 50, 'band': 'moderate'}

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / 'data').mkdir()
            (root / 'data' / 'software.json').write_text(json.dumps([{'id': 'one'}]))
            (root / 'data' / 'software-health.json').write_text(
                json.dumps({'items': [{'software_id': 'one', 'score': 50}]}))
            with patch.object(health_snapshot, 'ROOT', root), \
                 patch.object(health_snapshot, 'TOKEN', 'x'), \
                 patch.object(health_snapshot, 'CLIENT', health_snapshot.CLIENT), \
                 patch.object(health_snapshot, 'GitHubGraphQLClient', DummyGraphQLClient), \
                 patch.object(health_snapshot, 'collect', fake_collect), \
                 patch.object(sys, 'argv', ['health_snapshot.py', '--graphql', '--workers', '1']):
                with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                    rc = health_snapshot.main()
            diagnostics = json.loads(
                (root / 'data' / 'software-health-diagnostics.json').read_text())
        self.assertEqual(rc, 0)
        self.assertEqual(diagnostics['github_requests'], 1)
        self.assertIsInstance(installed['client'], DummyGraphQLClient)


if __name__ == '__main__':
    unittest.main()
