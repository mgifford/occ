"""Regression checks for the approved baseline and current preservation observation."""
import html
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import content_preservation as cp  # noqa: E402


CONTENT_DIR = ROOT / "docs" / "content-design"


class ContentPreservationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = json.loads((CONTENT_DIR / "preservation-baseline.json").read_text())
        cls.current = cp.finalise_observation(cp.collect_observation(ROOT))
        cls.committed_observation = json.loads(
            (CONTENT_DIR / "preservation-observation.json").read_text()
        )
        cls.comparison = cp.compare_observations(cls.baseline, cls.current)
        cls.decisions = cp.load_decisions(CONTENT_DIR / "preservation-review-decisions.json")
        cls.gate = cp.review_gate(cls.comparison, cls.decisions)

    def test_approved_baseline_has_a_valid_identity_and_digest(self):
        self.assertEqual(cp.validate_base_identity(self.baseline), [])
        self.assertEqual(self.baseline.get("artifact"), "baseline")
        # The active baseline can be promoted after explicit review. Do not pin
        # the test to one historical baseline identifier.
        self.assertTrue(self.baseline.get("baseline_id"))
        self.assertTrue(self.baseline.get("approved_on"))
        self.assertTrue(self.baseline.get("approved_by"))
        self.assertTrue(self.baseline.get("approval_basis"))

    def test_committed_observation_matches_a_fresh_recalculation(self):
        self.assertEqual(self.committed_observation, self.current)
        self.assertNotIn("git_commit", self.committed_observation)

    def test_no_unreviewed_content_changes(self):
        self.assertFalse(
            self.gate["review_required"],
            "The preservation comparison contains unreviewed substantive changes. "
            "Review preservation-comparison.md and add a documented decision or correct "
            f"the regression. First findings: {self.gate['unreviewed'][:10]}",
        )

    def test_fragment_references_resolve_to_actual_html_targets(self):
        self.assertEqual(self.current["broken_fragment_references"], [])
        self.assertEqual(self.current["missing_linked_resources"], [])

    def test_baseline_comparison_uses_actual_targets_not_link_targets(self):
        for page, identifiers in self.baseline["fragment_targets_by_page"].items():
            self.assertEqual(
                identifiers,
                self.baseline["fragments_by_page"].get(page, []),
                f"{page}: the compatibility anchor fields disagree",
            )
        # Every baseline anchor is an observed ID, not merely a link destination.
        for page, references in self.current["fragment_targets_by_page"].items():
            self.assertGreater(len(set(references)), 0, page)

    def test_redirect_declarations_have_public_implementations(self):
        declaration_path = CONTENT_DIR / "preservation-redirects.json"
        declarations = json.loads(declaration_path.read_text()).get("redirects", {})
        self.assertEqual(cp.validate_redirects(ROOT, declarations), [])

    def test_mcp_resource_destinations_are_protected(self):
        self.assertEqual(
            cp.mcp_destination_errors(self.baseline, self.current),
            [],
        )

    def test_historical_search_fragment_has_a_compatible_target(self):
        self.assertIn(
            "knowledge-query",
            self.current["fragment_targets_by_page"].get("search.html", []),
        )

    def test_monthly_snapshot_workflow_rebuilds_search_and_preservation(self):
        workflow = (ROOT / ".github" / "workflows" / "snapshot.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("actions/setup-node@v4", workflow)
        commands = [
            "python3 tools/build.py",
            "python3 tools/build_site_search.py",
            "python3 tools/content_inventory.py",
            "python3 tools/check.py",
        ]
        positions = [workflow.index(command) for command in commands]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("preservation-comparison.md", workflow)
        self.assertIn("does not approve substantive changes", workflow)

    def test_source_references_and_licensing_are_in_the_observation(self):
        self.assertIn("fields.offline_limitations",
                      self.current["qualifications"]["governance:standard-openehr"])
        self.assertIn("fields.independent_implementation_evidence",
                      self.current["qualifications"]["governance:standard-openehr"])
        self.assertTrue(self.current["assessment_results"])
        self.assertEqual(self.current["assessment_results"]["starter-ehrbase-lhr"]["result"],
                         "pass")
        self.assertEqual(self.current["assessment_results"]["starter-cabolabs-ehrserver-lhr"]["result"],
                         "partial")
        self.assertEqual(self.current["assessment_results"]["starter-hapi-fhir-exchange"]["result"],
                         "pass")
        self.assertEqual(self.current["assessment_results"]["starter-opencr-registry"]["result"],
                         "partial")
        self.assertTrue(self.current["source_references"]["assessment:starter-ehrbase-lhr"])
        self.assertEqual(self.current["licensing"]["fhir-bridge"]["classification"], "unknown")

    def test_content_surface_is_not_only_identifiers(self):
        self.assertTrue(self.current["content_sections"])
        self.assertTrue(self.current["tables"])
        self.assertTrue(self.current["image_alternatives"])
        self.assertTrue(self.current["svg_text_alternatives"])
        self.assertTrue(self.current["structured_fields"])
        self.assertTrue(self.current["linked_resources"])

    def test_smart_guidelines_and_smart_on_fhir_have_distinct_expansions(self):
        glossary = json.loads((ROOT / "data" / "glossary.json").read_text())
        expansions = {entry["term"]: entry.get("expansion") for entry in glossary["entries"]}
        self.assertEqual(
            expansions["SMART Guidelines"],
            "Standards-based, Machine-readable, Adaptive, Requirements-based and Testable",
        )
        self.assertEqual(
            expansions["SMART"],
            "Substitutable Medical Applications, Reusable Technologies",
        )
        glossary_html = (ROOT / "glossary.html").read_text(encoding="utf-8")
        self.assertIn('id="smart-guidelines"', glossary_html)
        self.assertIn("Standards-based, Machine-readable, Adaptive, Requirements-based and Testable", glossary_html)

    def test_generated_pages_do_not_call_smart_guidelines_smart_on_fhir(self):
        wrong = re.sub(
            r"\s+",
            "",
            "Substitutable Medical Applications, Reusable Technologies (SMART) Guidelines",
        )
        offenders = []
        for page in self.current["html_files"]:
            text = (ROOT / page).read_text(encoding="utf-8")
            plain = re.sub(r"\s+", "", html.unescape(re.sub(r"<[^>]+>", " ", text)))
            if wrong in plain:
                offenders.append(page)
        self.assertFalse(
            offenders,
            f"Generated pages still confuse WHO SMART Guidelines with SMART on FHIR: {offenders}",
        )


if __name__ == "__main__":
    unittest.main()
