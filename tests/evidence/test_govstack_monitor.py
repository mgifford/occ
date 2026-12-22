"""Offline tests for the GovStack revision monitor: no network, no real issues."""
import copy
import json
import sys
import unittest
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import govstack_monitor as monitor  # noqa: E402


class GovStackMonitorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = json.loads((ROOT / 'data/govstack-monitor-baseline.json').read_text())
        cls.by_number = {s['specification']: s for s in cls.baseline['snapshots']}
        cls.wallet = cls.by_number['wallet']
        cls.document = cls.by_number['document-management']

    def candidate(self, base, **updates):
        candidate = copy.deepcopy(base)
        candidate.update(updates)
        return candidate

    def test_baseline_has_three_reviewed_snapshots(self):
        self.assertEqual(len(self.baseline['snapshots']), 3)
        self.assertEqual(len({s['source_key'] for s in self.baseline['snapshots']}), 3)
        self.assertEqual(len(self.wallet['requirements']), 102)
        self.assertEqual(len(self.document['requirements']), 150)
        for snapshot in self.baseline['snapshots']:
            self.assertEqual(monitor.validate_snapshot(snapshot), [])

    def test_no_change(self):
        changes, errors = monitor.compare_snapshots(self.wallet, copy.deepcopy(self.wallet))
        self.assertEqual(changes, [])
        self.assertEqual(errors, [])
        report = monitor.build_report(self.baseline, {self.wallet['source_key']: copy.deepcopy(self.wallet)})
        self.assertEqual(report['result'], 'no-change')
        self.assertIn('No material change.', monitor.render_markdown(report))

    def test_one_changed_requirement(self):
        changed = self.candidate(self.wallet)
        req = next(r for r in changed['requirements'] if r['id'] == '14')
        req['level'] = 'REQUIRED'
        changes, errors = monitor.compare_snapshots(self.wallet, changed)
        self.assertEqual(errors, [])
        one = next(c for c in changes if c['kind'] == 'requirement' and c['key'] == 'id:14')
        self.assertEqual(one['change'], 'changed')
        self.assertEqual(one['source_key'], self.wallet['source_key'])
        self.assertTrue(one['next_step'])
        report = monitor.build_report(self.baseline, {self.wallet['source_key']: changed})
        self.assertEqual(report['result'], 'changed')
        self.assertEqual(report['digest'], monitor.build_report(
            self.baseline, {self.wallet['source_key']: changed})['digest'])
        context = report['impact'][self.wallet['source_key']]
        self.assertEqual(context['profiles'], ['document-management', 'wallet'])
        self.assertIn('OCC-GOVSTACK-WALLET-R001', context['occ_requirement_ids'])
        self.assertTrue(context['procurement_rows'])

    def test_removed_module(self):
        changed = self.candidate(self.wallet)
        changed['modules'] = [m for m in changed['modules'] if m['id'] != 'proximity-presentation']
        changes, errors = monitor.compare_snapshots(self.wallet, changed)
        self.assertEqual(errors, [])
        removed = [c for c in changes if c['kind'] == 'module' and c['change'] == 'removed']
        self.assertIn('proximity-presentation', [c['key'] for c in removed])
        self.assertTrue(all(c['next_step'] for c in changes))

    def test_removed_module_requires_source_not_timeout(self):
        # A fetch failure is not represented as a candidate snapshot and cannot become a removal.
        report = monitor.build_report(
            self.baseline, {}, failures=[{'source_key': self.wallet['source_key'],
                                           'kind': 'timeout', 'message': 'request timed out',
                                           'last_successful_check': '2026-12-22'}])
        self.assertEqual(report['result'], 'failed')
        self.assertEqual(report['changes'], [])
        self.assertIn('request timed out', monitor.render_markdown(report))
        self.assertIn('reviewed baseline is preserved', monitor.render_markdown(report))

    def test_reused_identifier_in_two_repositories_does_not_collide(self):
        a = self.candidate(self.wallet, source_key='repo-a', repository='https://example.invalid/a')
        b = self.candidate(self.wallet, source_key='repo-b', repository='https://example.invalid/b')
        b_changed = copy.deepcopy(b)
        next(r for r in b_changed['requirements'] if r['id'] == '14')['level'] = 'MUST'
        a_changes, _ = monitor.compare_snapshots(a, copy.deepcopy(a))
        b_changes, _ = monitor.compare_snapshots(b, b_changed)
        self.assertEqual(a_changes, [])
        changed = [c for c in b_changes if c['kind'] == 'requirement' and c['key'] == 'id:14']
        self.assertEqual(len(changed), 1)
        self.assertEqual(changed[0]['source_key'], 'repo-b')
        self.assertEqual(changed[0]['repository'], 'https://example.invalid/b')
        self.assertNotEqual(a['source_key'], b['repository'])

    def test_malformed_metadata_is_reported_without_changes(self):
        changed = self.candidate(self.wallet)
        del changed['declared_version']
        changes, errors = monitor.compare_snapshots(self.wallet, changed)
        self.assertEqual(changes, [])
        self.assertTrue(any('declared_version' in e for e in errors), errors)
        report = monitor.build_report(self.baseline, {self.wallet['source_key']: changed})
        self.assertEqual(report['result'], 'invalid')
        self.assertTrue(report['sources'][0]['errors'])

    def test_fetch_failure_rate_limit_timeout_size_and_url(self):
        class RateLimited:
            calls = 0
            def __call__(self, request, timeout=None):
                self.calls += 1
                raise urllib.error.HTTPError(request.full_url, 429, 'rate limit', {}, None)

        class TimedOut:
            calls = 0
            def __call__(self, request, timeout=None):
                self.calls += 1
                raise TimeoutError('timed out')

        allowed = {'raw.githubusercontent.com'}
        url = 'https://raw.githubusercontent.com/example/repo/main/metadata.yml'
        rate_opener = RateLimited()
        rate = monitor.fetch_url(url, allowed_hosts=allowed, retries=2, opener=rate_opener)
        self.assertFalse(rate['ok'])
        self.assertEqual(rate['kind'], 'rate-limited')
        self.assertEqual(rate_opener.calls, 1)

        timeout_opener = TimedOut()
        timed = monitor.fetch_url(url, allowed_hosts=allowed, retries=2, opener=timeout_opener)
        self.assertEqual(timed['kind'], 'timeout-or-network')
        self.assertEqual(timeout_opener.calls, 3)

        class Huge:
            status = 200
            headers = {}
            def read(self, n):
                return b'x' * (n + 1)

        big = monitor.fetch_url(url, allowed_hosts=allowed, max_bytes=10, opener=lambda r, timeout=None: Huge())
        self.assertFalse(big['ok'])
        self.assertEqual(big['kind'], 'too-large')

        off_host = monitor.fetch_url('https://example.invalid/x', allowed_hosts=allowed)
        self.assertFalse(off_host['ok'])
        self.assertEqual(off_host['kind'], 'url-not-configured')

    def test_repeated_run_and_managed_issue_suppression(self):
        changed = self.candidate(self.wallet)
        next(r for r in changed['requirements'] if r['id'] == '14')['status'] = 'DEPRECATED'
        report = monitor.build_report(self.baseline, {self.wallet['source_key']: changed})
        again = monitor.build_report(self.baseline, {self.wallet['source_key']: changed})
        self.assertEqual(report['digest'], again['digest'])
        body = monitor.update_managed_section('Human note: keep this.\n\n', report)
        self.assertIn('Human note: keep this.', body)
        issue = {'body': body, 'digest': report['digest'], 'state': 'open', 'labels': ['govstack-monitor']}
        self.assertEqual(monitor.issue_action(report, issue)['action'], 'none')
        issue['digest'] = '000000000000'
        self.assertEqual(monitor.issue_action(report, issue)['action'], 'update')

    def test_resolved_report_closes_only_bot_owned_issue(self):
        no_change = {s['source_key']: copy.deepcopy(s) for s in self.baseline['snapshots']}
        report = monitor.build_report(self.baseline, no_change)
        self.assertEqual(report['result'], 'no-change')
        issue = {'body': monitor.managed_section(report), 'digest': '000000000000',
                 'state': 'open', 'labels': ['govstack-monitor']}
        self.assertEqual(monitor.issue_action(report, issue)['action'], 'close')
        human = {'body': 'Hand-written issue with no managed section', 'digest': None,
                 'state': 'open', 'labels': ['govstack-monitor']}
        self.assertEqual(monitor.issue_action(report, human)['action'], 'skip-human-issue')

    def test_rollback_returns_to_no_change(self):
        changed = self.candidate(self.wallet)
        next(r for r in changed['requirements'] if r['id'] == '14')['level'] = 'MUST'
        self.assertTrue(monitor.compare_snapshots(self.wallet, changed)[0])
        rolled_back = copy.deepcopy(self.wallet)
        self.assertEqual(monitor.compare_snapshots(self.wallet, rolled_back)[0], [])
        self.assertEqual(self.wallet['revision'], rolled_back['revision'])

    def test_report_shows_failures_separately_and_dry_run_is_markdown(self):
        report = monitor.build_report(self.baseline, {}, failures=[
            {'source_key': self.wallet['source_key'], 'kind': 'rate-limited',
             'message': 'HTTP 429 rate limit', 'last_successful_check': '2026-12-22'}])
        text = monitor.render_markdown(report)
        self.assertIn('Fetch and validation failures (separate)', text)
        self.assertIn('HTTP 429 rate limit', text)
        self.assertTrue(text.startswith('# GovStack revision monitor'))
        self.assertEqual(report['changes'], [])
        self.assertEqual(report['fetch_failures'][0]['kind'], 'rate-limited')


    def test_mocked_issue_writes_create_update_close_and_never_touch_human_issue(self):
        class FakeClient:
            def __init__(self, issues=None):
                self.issues = list(issues or [])
                self.created = None
                self.updated = []
                self.closed = []
            def list_issues(self, label):
                return self.issues
            def create_issue(self, title, body, labels):
                self.created = {'title': title, 'body': body, 'labels': labels}
                return {'number': 1, 'html_url': 'mock://issue/1'}
            def update_issue(self, number, body):
                self.updated.append((number, body))
            def close_issue(self, number):
                self.closed.append(number)

        config = json.loads((ROOT / 'data/govstack-monitor.json').read_text())
        changed = self.candidate(self.wallet)
        next(r for r in changed['requirements'] if r['id'] == '14')['level'] = 'MUST'
        report = monitor.build_report(self.baseline, {self.wallet['source_key']: changed})
        client = FakeClient()
        self.assertEqual(monitor.manage_issue(report, client, config)['action'], 'create')
        self.assertIn(monitor.MANAGED_START, client.created['body'])
        issue = {'number': 7, 'title': config['managed_issue']['title'], 'body': client.created['body'],
                 'state': 'open', 'html_url': 'mock://issue/7',
                 'labels': [{'name': 'govstack-monitor'}]}
        self.assertEqual(monitor.manage_issue(report, FakeClient([issue]), config)['action'], 'none')
        issue['body'] = issue['body'].replace(report['digest'], 'ffffffffffff')
        self.assertEqual(monitor.manage_issue(report, FakeClient([issue]), config)['action'], 'update')
        resolved = monitor.build_report(self.baseline, {x['source_key']: copy.deepcopy(x)
                                                         for x in self.baseline['snapshots']})
        issue['body'] = issue['body'].replace('ffffffffffff', report['digest'])
        self.assertEqual(monitor.manage_issue(resolved, FakeClient([issue]), config)['action'], 'close')
        human = {'body': 'Human issue without managed section', 'title': 'Human GovStack task'}
        self.assertEqual(monitor.manage_issue(report, FakeClient([human]), config)['action'], 'create')
        ambiguous = [issue, copy.deepcopy(issue)]
        self.assertEqual(monitor.manage_issue(report, FakeClient(ambiguous), config)['action'], 'ambiguous-issues')


    def test_example_dry_run_and_mcp_response_match_source_ids(self):
        report = (ROOT / 'demo/govstack-monitor/dry-run-one-requirement-change.md').read_text()
        example = json.loads((ROOT / 'docs/mcp/govstack-mapping-example.json').read_text())
        source_key = example['sources'][0]['source_key']
        self.assertEqual(source_key, 'govstack-wallet-beta-preview-180a420b')
        self.assertIn(source_key, report)
        self.assertEqual(example['mappings'][0]['source_key'], source_key)
        self.assertIn(example['mappings'][0]['source']['revision'][:8], report)
        self.assertEqual(example['state'], 'reviewed')
        self.assertEqual(example['mappings'][0]['mapping_id'], 'GVM-WALLET-001')
        self.assertIn('not authority to read the whole history', example['scoped_answer'])


if __name__ == '__main__':
    unittest.main()
