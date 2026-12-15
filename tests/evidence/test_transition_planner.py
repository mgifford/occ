"""Tests for transition guidance, planner rules and generated plans."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))

from transition_planner import build_plan, matching_rules  # noqa: E402


class TransitionGuidanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.transitions = json.loads((ROOT / 'data' / 'transitions.json').read_text())
        cls.software = {s['id']: s for s in json.loads((ROOT / 'data' / 'software.json').read_text())}
        cls.example = json.loads((ROOT / 'demo' / 'scenarios' / 'example-transition-plan.json').read_text())

    def test_all_required_patterns_exist(self):
        ids = {p['id'] for p in self.transitions['patterns']}
        expected = {'strangler_fig', 'anti_corruption_layer', 'parallel_run', 'branch_by_abstraction',
                    'expand_and_contract', 'change_data_capture', 'standards_based_facade', 'ui_composition',
                    'event_driven_integration', 'canary_deployment', 'replatforming', 'historical_archival',
                    'data_first_modernization'}
        self.assertEqual(ids, expected)

    def test_every_pattern_has_required_guidance_fields(self):
        for pattern in self.transitions['patterns']:
            for field in ('definition', 'references', 'starting_conditions', 'expected_benefits',
                          'prerequisites', 'clinical_and_operational_risks', 'accessibility_implications',
                          'data_governance_implications', 'rollback_considerations', 'building_blocks',
                          'candidate_software', 'evidence_required', 'avoid_when'):
                self.assertTrue(pattern.get(field), f"{pattern['id']} missing {field}")

    def test_example_plan_matches_planner_and_claims_nothing(self):
        scenario = self.example['scenario']
        plan = build_plan(self.transitions, scenario, self.software)
        self.assertEqual(plan, self.example)
        self.assertEqual(plan['clinical_approval_claimed'], False)
        self.assertEqual(plan['production_readiness'], 'not_assessed')
        self.assertTrue(plan['clinical_authority']['transfer_requires_approval'])
        self.assertTrue(plan['candidate_software'])
        self.assertTrue(all(item['status'] != 'production' for item in plan['candidate_software']))

    def test_minimal_disruption_rules_include_comparison(self):
        rules = self.transitions['planner_rules']
        matched = matching_rules(rules, {'source_type': 'proprietary_ehr', 'clinical_disruption_tolerance': 'minimal'})
        suggested = {pid for rule in matched for pid in rule['suggest']}
        self.assertIn('parallel_run', suggested)
        self.assertIn('strangler_fig', suggested)

    def test_restricted_access_does_not_promise_automatic_conversion(self):
        scenario = {'source_type': 'restricted_or_undocumented_access', 'data_access': 'limited_or_unknown'}
        plan = build_plan(self.transitions, scenario, self.software)
        self.assertIn('data_first_modernization', plan['candidate_patterns'])
        self.assertTrue(any('do not claim complete conversion' in x.lower() or 'remains unknown' in x.lower()
                            for x in plan['known_limitations']))

    def test_data_first_is_an_entry_point_not_a_mandatory_sequence(self):
        sequence = self.transitions['data_first_modernization']['data_first_sequence']
        self.assertIn('Discover existing information', sequence)
        self.assertIn('Replace components selectively', sequence)
        self.assertIn('not a mandatory sequence', self.transitions['data_first_modernization']['summary'].lower())

    def test_questions_map_to_existing_gap_ids(self):
        gap_ids = {g['id'] for g in json.loads((ROOT / 'data' / 'gaps.json').read_text())['items']}
        for question in self.transitions['research_questions']:
            self.assertTrue(set(question['gap_ids']).issubset(gap_ids), question['id'])
            self.assertTrue(question['deliverable'])
            self.assertTrue(question['evidence_requirements'])
            self.assertTrue(question['limitations'])


if __name__ == '__main__':
    unittest.main()
