"""Offline checks for the OCC-GOVSTACK-INFORMATION-MEDIATOR-R001 X-Road kit."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(path):
    return json.loads((ROOT / path).read_text())


class XroadKitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol = load('demo/xroad-assessment/protocol.json')
        cls.report = load('demo/xroad-assessment/evidence/xroad-run.json')

    def test_report_is_partial_with_two_failed_checks(self):
        self.assertEqual(self.report['status'], 'completed-with-findings')
        self.assertFalse(self.report['passed'])
        self.assertEqual(self.report['outcome'], 'partial')
        self.assertEqual(len(self.report['checks']), 23)
        self.assertEqual([c['id'] for c in self.report['checks'] if c['result'] == 'fail'],
                         ['clinical_profile_validation_rejects_invalid', 'purpose_claim_validation'])
        self.assertEqual(self.report['acceptance'][1]['result'], 'partial')

    def test_authorized_exchange_and_audit_are_recorded(self):
        obs = self.report['observations']
        self.assertEqual(obs['authorized']['http_status'], 200)
        self.assertEqual(obs['authorized']['headers']['x-road-client'], 'DEV/COM/4321/TestClient')
        self.assertEqual(obs['authorized']['headers']['x-road-service'],
                         'DEV/COM/1234/TestService/mock1')
        self.assertIn('x-road-request-hash', obs['authorized']['headers'])
        self.assertEqual(len(obs['authorized_message_log']), 2)
        self.assertTrue(all(x['signed'] for x in obs['authorized_message_log']))
        self.assertFalse(any(x['has_payload_marker'] for x in obs['all_inspected_message_log']))

    def test_denial_and_monitoring_reason_are_recorded(self):
        self.assertEqual(self.report['observations']['denied_endpoint']['http_status'], 500)
        self.assertEqual(self.report['observations']['denied_endpoint']['headers']['x-road-error'],
                         'server.serverproxy.access_denied')
        row = self.report['operational_denied']
        self.assertFalse(row['succeeded'])
        self.assertEqual(row['fault_code'], 'server.serverproxy.access_denied')
        self.assertIn('TestService/restapi', row['fault_string'])

    def test_scope_gaps_are_explicit(self):
        self.assertEqual(self.report['checks'][-1]['result'], 'fail')
        self.assertTrue(self.report['requirement_scope_gap']['purpose_validation'].startswith('not present in tested'))
        self.assertTrue(self.report['observations']['invalid_payload_was_echoed'])
        self.assertEqual(self.protocol['dev_stack']['setup_hurl_original_sha256'],
                         '053e87e9a9b6e21275b5b9cbbf0dd6bfd3b53c66dee0064586e27603643fe74f')


if __name__ == '__main__':
    unittest.main()
