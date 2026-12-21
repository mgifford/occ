"""Regression checks for the Phase 1A/1B close-out presentation repair."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import content_preservation as cp  # noqa: E402
from content_preservation import Element, parse_dom  # noqa: E402


def _walk(node):
    yield node
    for child in node.children:
        if isinstance(child, Element):
            yield from _walk(child)


def _classes(node):
    return set(node.attrs.get("class", "").split())


def _text(node):
    return "".join(child if isinstance(child, str) else _text(child) for child in node.children)


class PhaseOneCloseOutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.css = (ROOT / "assets" / "site.css").read_text(encoding="utf-8")
        cls.adoption = (ROOT / "adoption.html").read_text(encoding="utf-8")
        cls.dom = parse_dom(cls.adoption)
        cls.closeout_dir = ROOT / "docs" / "content-design" / "phase-1a-1b-closeout"

    def test_step_counters_and_card_styles_are_direct_child_scoped(self):
        self.assertRegex(self.css, r"\.steps\s*>\s*li\s*\{[^}]*counter-increment\s*:\s*step")
        self.assertRegex(self.css, r"\.steps\s*>\s*li::before\s*\{[^}]*content\s*:\s*counter\(step")
        self.assertNotRegex(self.css, r"\.steps\s+li\s*\{[^}]*counter-increment")
        self.assertNotRegex(self.css, r"\.steps\s+li::before\s*\{")
        self.assertIn(':root:not([data-theme="light"]) .steps > li,', self.css)
        self.assertIn(':root[data-theme="dark"] .steps > li,', self.css)
        # The descendant min-width rule remains deliberately: it protects the
        # previous 320 px reflow fix without giving nested items step styling.
        self.assertRegex(self.css, r"\.steps\s+li\s*\{\s*min-width:\s*0;\s*\}")

    def test_pathway_has_four_direct_steps_and_ordinary_nested_questions(self):
        section = next(
            node for node in _walk(self.dom)
            if node.tag == "section" and node.attrs.get("id") == "first-step-pathway"
        )
        steps = next(
            node for node in _walk(section)
            if node.tag == "ol" and "steps" in _classes(node)
        )
        direct = [
            child for child in steps.children
            if isinstance(child, Element) and child.tag == "li"
        ]
        self.assertEqual(len(direct), 4)
        expected = [
            "Identify one useful problem",
            "Understand current systems and clinical information",
            "Evaluate one bounded service",
            "Validate before expanding",
        ]
        for index, (item, heading) in enumerate(zip(direct, expected, strict=True), start=1):
            strong = next(
                child for child in item.children
                if isinstance(child, Element) and child.tag == "strong"
            )
            self.assertEqual(_text(strong).strip(), heading)
            self.assertNotRegex(_text(strong), r"\bstep\s*\d+", f"step {index} is authored twice")
            nested = [
                child for child in _walk(item)
                if child.tag == "ul" and "candidates" in _classes(child)
            ]
            self.assertTrue(nested, f"step {index} has no nested candidate list")
            self.assertGreater(
                sum(isinstance(child, Element) and child.tag == "li" for child in nested[0].children),
                0,
            )

    def test_closeout_review_state_matches_its_immutable_snapshot(self):
        state = json.loads((self.closeout_dir / "review-state.json").read_text(encoding="utf-8"))
        snapshot = json.loads(
            (ROOT / "docs" / "content-design" / state["comparison_snapshot"]).read_text(encoding="utf-8")
        )
        self.assertEqual(state["observation_sha256"], snapshot["observation_sha256"])
        self.assertEqual(state["comparison_sha256"], cp._sha256_object(snapshot))
        self.assertEqual(state["comparison_summary"], {
            key: snapshot["summary"][key]
            for key in ("added", "modified", "removed", "relocated", "requires_review")
        })


if __name__ == "__main__":
    unittest.main()
