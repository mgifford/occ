"""Offline tests for the GovStack procurement evidence register and generated surfaces."""
import copy
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

import govstack_procurement as procurement  # noqa: E402


class GovStackProcurementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads((ROOT / 'data/govstack-procurement.json').read_text())
        cls.requirements = json.loads((ROOT / 'data/requirements.json').read_text())['items']
        cls.mappings = json.loads((ROOT / 'data/govstack-mappings.json').read_text())
        cls.html = (ROOT / 'adoption.html').read_text()
        match = re.search(
            r'<section[^>]*id=(?:"govstack-procurement-evidence"|govstack-procurement-evidence)[^>]*>',
            cls.html)
        cls.section = cls.html[match.end():].split('</section>', 1)[0]
        cls.markdown = (ROOT / 'demo/govstack-procurement/procurement-evidence.md').read_text()

    def validate(self, doc=None):
        return procurement.validate_govstack_procurement(
            doc or self.doc, self.requirements, self.mappings, ROOT)

    def test_current_register_is_valid(self):
        self.assertEqual(self.validate(), [])
        self.assertEqual(len(self.doc['items']), 7)
        self.assertEqual(self.doc['qualified_suppliers'], [])
        self.assertTrue(self.doc['no_supplier_qualified'])
        self.assertTrue(self.doc['counterexample']['illustrative_only'])
        self.assertEqual(self.doc['counterexample']['qualification'], 'not-qualified')

    def test_rows_trace_to_requirements_mapping_or_proposed_test(self):
        mapping_ids = {x['id'] for x in self.mappings['items']}
        requirement_ids = {x['id'] for x in self.requirements}
        for item in self.doc['items']:
            self.assertTrue(item['requirement_ids'])
            self.assertTrue(set(item['requirement_ids']) <= requirement_ids, item['id'])
            self.assertTrue(set(item['mapping_ids']) <= mapping_ids, item['id'])
            self.assertTrue(item['acceptance_steps'], item['id'])
            self.assertTrue(item['expected_result'], item['id'])
            self.assertTrue(item['patient_need'], item['id'])
            self.assertEqual(item['qualification'], 'not-qualified')

    def test_all_required_procurement_examples_are_present(self):
        topics = {x['topic'] for x in self.doc['items']}
        for topic in ('minimum-disclosure', 'offline-freshness', 'expired-guardian-authority',
                      'access-to-one-certificate', 'corrections', 'export', 'replacement-of-supplier'):
            self.assertIn(topic, topics)

    def test_pass_without_evidence_is_rejected(self):
        broken = copy.deepcopy(self.doc)
        row = next(x for x in broken['items'] if x['evidence']['outcome'] == 'pass')
        row['evidence']['evidence_reference'] = None
        errors = self.validate(broken)
        self.assertTrue(any('a pass needs an evidence reference' in e for e in errors), errors)

    def test_incorrect_independence_is_rejected(self):
        broken = copy.deepcopy(self.doc)
        row = next(x for x in broken['items'] if x['evidence']['method'] == 'synthetic')
        row['evidence']['independence'] = 'independent'
        errors = self.validate(broken)
        self.assertTrue(any('and independence' in e for e in errors), errors)

    def test_unsupported_applicability_is_rejected(self):
        broken = copy.deepcopy(self.doc)
        row = next(x for x in broken['items'] if x['applicability']['state'] == 'conditional')
        row['applicability']['condition'] = ''
        errors = self.validate(broken)
        self.assertTrue(any('conditional applicability needs a condition' in e for e in errors), errors)
        broken = copy.deepcopy(self.doc)
        row = next(x for x in broken['items'] if x['evidence']['outcome'] == 'pass')
        row['applicability'] = {'state': 'not-applicable', 'condition': None}
        errors = self.validate(broken)
        self.assertTrue(any('pass cannot be recorded when applicability is not-applicable' in e for e in errors), errors)

    def test_a_hidden_failure_cannot_be_reported_as_pass(self):
        broken = copy.deepcopy(self.doc)
        row = next(x for x in broken['items'] if x['evidence']['outcome'] == 'pass')
        row['evidence']['known_failures'] = ['privacy or access-control failure']
        errors = self.validate(broken)
        self.assertTrue(any('a pass hides a known failure' in e for e in errors), errors)

    def test_unknown_evidence_stays_pending_and_never_qualified(self):
        pending = [x for x in self.doc['items'] if x['evidence']['outcome'] == 'pending']
        self.assertTrue(pending)
        for row in pending:
            self.assertEqual(row['evidence']['method'], 'none')
            self.assertEqual(row['evidence']['independence'], 'unknown')
            self.assertTrue(row['evidence']['limitations'])
        broken = copy.deepcopy(self.doc)
        broken['qualified_suppliers'] = ['fictional-supplier']
        self.assertTrue(any('no supplier is qualified' in e for e in self.validate(broken)))
        broken = copy.deepcopy(self.doc)
        broken['items'][0]['qualification'] = 'qualified'
        self.assertTrue(any('no supplier is qualified' in e for e in self.validate(broken)))

    def test_no_total_score_or_ranking_is_allowed(self):
        broken = copy.deepcopy(self.doc)
        broken['total_score'] = 95
        self.assertTrue(any('total score' in e for e in self.validate(broken)))

    def test_procurement_priority_is_not_an_evidence_outcome(self):
        self.assertIn('buyer decision', self.doc['priority_rule'])
        self.assertNotIn('priority', self.doc['items'][0])
        self.assertIn('aggregation_rule', self.doc)

    def test_html_and_markdown_exports_agree_on_ids_and_outcomes(self):
        self.assertEqual(self.markdown, procurement.render_markdown(self.doc, self.mappings))
        self.assertTrue(self.section.strip())
        for item in self.doc['items']:
            self.assertIn(item['id'], self.section)
            self.assertIn(item['id'], self.markdown)
            self.assertIn(f"**Outcome:** {item['evidence']['outcome']}", self.markdown)
            self.assertIn(item['evidence']['outcome'], self.section)
        self.assertIn('No total score, ranking or blanket qualification', self.section)
        self.assertIn('none', self.section.lower())
        self.assertIn('no supplier is qualified', self.section.lower())

    def test_html_table_structure_and_manual_checks_are_present(self):
        self.assertIn('<caption>Procurement evidence rows', self.section)
        self.assertIn('scope="col"', self.section)
        self.assertIn('Manual accessibility checks — not run', self.section)
        self.assertIn('docs/procurement/govstack-accessibility-manual-scripts.md', self.section)
        self.assertIn('Portable Markdown export', self.section)
        for check in self.doc['manual_checks']:
            self.assertEqual(check['status'], 'not-run')
            self.assertIn(check['id'], self.section)
        self.assertIn('WCAG 2.2 AA', self.doc['manual_check_criteria'])
        self.assertIn('WCAG 2.2 Level AA', (ROOT / 'docs/procurement/govstack-accessibility-manual-scripts.md').read_text())

    def test_counterexample_keeps_community_health_separate(self):
        c = self.doc['counterexample']
        self.assertIn('strong', c['community_health_signal'].lower())
        self.assertEqual(c['privacy_or_access_control_outcome'], 'fail')
        self.assertEqual(c['qualification'], 'not-qualified')
        self.assertIn('community health', self.doc['community_health_rule'].lower())
        self.assertIn('fictional', c['explanation'].lower())


if __name__ == '__main__':
    unittest.main()
