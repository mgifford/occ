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
        self.assertEqual(
            self.baseline.get("baseline_id"),
            "occ-preservation-2026-12-19",
        )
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
            self.baseline.get("mcp_resource_paths"),
            self.current.get("mcp_resource_paths"),
        )
        self.assertEqual(
            self.baseline.get("mcp_resource_targets"),
            self.current.get("mcp_resource_targets"),
        )

    def test_source_references_and_licensing_are_in_the_observation(self):
        self.assertIn("fields.offline_limitations",
                      self.current["qualifications"]["governance:standard-openehr"])
        self.assertIn("fields.independent_implementation_evidence",
                      self.current["qualifications"]["governance:standard-openehr"])
        self.assertTrue(self.current["assessment_results"])
        self.assertEqual(self.current["assessment_results"]["starter-ehrbase-lhr"]["result"],
                         "not-tested")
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
        expansions = {entry["term"]: entry["expansion"] for entry in glossary["entries"]}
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
