"""Structural and measurement checks for the Phase 1A/1B entry-point changes."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

CONTENT_DIR = ROOT / "docs" / "content-design"
PHASE_DIR = CONTENT_DIR / "phase-1a-1b"


class PhaseOneContentDesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.adoption = (ROOT / "adoption.html").read_text(encoding="utf-8")
        cls.observation = json.loads((CONTENT_DIR / "preservation-observation.json").read_text())
        cls.comparison = json.loads((CONTENT_DIR / "preservation-comparison.json").read_text())
        cls.sections = {section["key"]: section for section in cls.observation["content_sections"]}
        cls.before = json.loads((PHASE_DIR / "usability-before.json").read_text())
        cls.after = json.loads((PHASE_DIR / "usability-after.json").read_text())

    def test_home_has_one_approved_headline_and_supporting_statement(self):
        self.assertEqual(self.index.count("<h1"), 1)
        self.assertIn(
            "<h1>Better connected care.<br>More choice for everyone.</h1>",
            self.index,
        )
        self.assertIn("<title>Better connected care. More choice for everyone. | Open Care Commons</title>", self.index)
        self.assertIn('<p class="eyebrow">Care first. Choice always.</p>', self.index)
        self.assertIn("Find your institution&#x27;s starting point", self.index)
        self.assertIn('class="btn" href="adoption.html#adoption-entry"', self.index)
        self.assertIn('class="btn secondary" href="journeys.html"', self.index)
        self.assertIn('<p class="hero-secondary-link"><a href="architecture.html">Explore the technical architecture</a></p>', self.index)
        intro = (
            "Open Care Commons explores how hospitals, health authorities and communities can gradually "
            "modernize their technology using open standards and community-supported software, while "
            "preserving the health information patients depend on throughout their lives."
        )
        self.assertIn(intro, self.index)
        self.assertLess(self.index.index(intro), self.index.index('class="btn" href="adoption.html#adoption-entry"'))
        self.assertIn('href="adoption.html#starting-points"', self.index)
        self.assertEqual(
            self.observation["fragment_targets_by_page"]["adoption.html"].count("adoption-entry"),
            1,
        )

    def test_home_order_puts_purpose_behind_the_headline_before_old_detail(self):
        second = self.sections["index.html#__section-1"]
        self.assertEqual(second["heading"], "Better connected care. More choice for everyone.")
        keys = [section["key"] for section in self.observation["content_sections"]
                if section["key"].startswith("index.html#") and "__" not in section["anchor"]]
        expected_prefix = [
            "index.html#lifelong-information",
            "index.html#institutional-starting-points",
            "index.html#what-institutions-can-work-towards",
            "index.html#open-source-limits",
            "index.html#responsible-ai",
        ]
        self.assertEqual(keys[:len(expected_prefix)], expected_prefix)
        self.assertLess(
            keys.index("index.html#responsible-ai"),
            keys.index("index.html#six-commitments"),
        )
        self.assertLess(
            keys.index("index.html#what-institutions-can-work-towards"),
            keys.index("index.html#what-makes-care-feel-fragmented"),
        )

    def test_home_explains_lifelong_information_without_promising_access(self):
        text = self.index
        self.assertIn("Build healthcare infrastructure around the lifetime of the patient, not the lifetime of the software", text)
        self.assertIn("does not require one central database", text)
        self.assertIn("compatible standards alone do not grant access", text)
        self.assertIn("Access remains subject to appropriate permissions, governance, clinical responsibilities and applicable requirements", text)

    def test_institutional_entry_points_and_limits_are_present(self):
        for phrase in [
            "Hospitals and clinics",
            "Regional health authorities",
            "Indigenous nations and communities",
            "Health ministries and public healthcare networks",
            "not four separate architectures",
            "distinct governance arrangements and rights",
            "do not imply consultation with, or endorsement by, any Indigenous community",
        ]:
            self.assertIn(phrase, self.index)

    def test_benefits_link_existing_detail_and_stay_qualified(self):
        for phrase in [
            "Continuity of care",
            "Interoperability",
            "Digital sovereignty",
            "Security and resilience",
            "Future readiness",
            "Sustainability and accessibility",
            "not established or guaranteed outcomes",
            "architecture.html#information-continuity",
            "architecture.html#structural-and-semantic-interoperability",
            "architecture.html#federate-authority-and-information",
            "assurance.html#security-and-sovereignty",
            "architecture.html#intelligence-is-an-optional-service",
            "who-dpi-h.html#accessibility",
        ]:
            self.assertIn(phrase, self.index)

    def test_open_source_and_ai_copy_preserves_the_qualifications(self):
        for phrase in [
            "Open source alone does not establish security",
            "does not guarantee a healthy community",
            "Accessibility and sustainability require evaluation",
            "Proprietary components can participate in interoperable systems",
            "not every project listed in OCC is open source, clinically suitable or recommended for adoption",
            "Structured information alone does not guarantee safe or effective AI",
            "not all healthcare information should be reduced to structured fields",
            "Care and authoritative clinical records must remain usable without it",
            "not patient records",
        ]:
            self.assertIn(phrase, self.index)

    def test_adoption_starts_with_plain_language_and_existing_ctas(self):
        self.assertEqual(self.adoption.count("<h1"), 1)
        self.assertIn("<h1>Modernize one useful service at a time.</h1>", self.adoption)
        self.assertIn("<title>Modernize one useful service at a time. | Open Care Commons</title>", self.adoption)
        self.assertIn("Start small. Keep your options open.", self.adoption)
        self.assertIn("does not establish institutional readiness", self.adoption)
        self.assertIn("New to the terminology?", self.adoption)
        # The sentence must read the same apart from the generated source link after "openEHR".
        text = re.sub(r' \[<a class="source-link".*?</a>\]', "", self.adoption)
        self.assertIn("proposes openEHR as its clinical information foundation", text)
        self.assertIn('href="architecture.html#standards-and-their-responsibilities"', self.adoption)
        for href, text in [
            ("#starting-points", "Find a starting point"),
            ("#first-step-pathway", "Follow the four-step pathway"),
            ("#transition", "See an incremental transition"),
            ("#strangler-fig-overview", "Explore the Strangler Fig approach"),
            ("#data-first", "Explore data-first modernization"),
        ]:
            self.assertIn(f'href="{href}"', self.adoption)
            self.assertIn(text, self.adoption)

    def test_adoption_reorders_routes_before_terminology(self):
        keys = [section["key"] for section in self.observation["content_sections"]
                if section["key"].startswith("adoption.html#") and "__" not in section["anchor"]]
        self.assertEqual(keys[0], "adoption.html#adoption-entry")
        self.assertLess(keys.index("adoption.html#adoption-entry"), keys.index("adoption.html#starting-points"))
        self.assertLess(keys.index("adoption.html#starting-points"), keys.index("adoption.html#terminology-adoption-pathways"))
        self.assertLess(keys.index("adoption.html#strangler-fig-overview"), keys.index("adoption.html#terminology-adoption-pathways"))
        self.assertLess(keys.index("adoption.html#data-first"), keys.index("adoption.html#terminology-adoption-pathways"))
        self.assertIn("The three practical starting points above sit inside these five programme pathways.", self.adoption)

    def test_adoption_step_pathway_example_and_decisions_are_present(self):
        for phrase in [
            "A practical first-step pathway",
            "Identify one useful problem",
            "Understand current systems and clinical information",
            "Evaluate one bounded service",
            "Validate before expanding",
            "An existing hospital could introduce a",
            "community follow-up assessment",
            "What should our organization investigate first?",
            "Reading this page does not establish institutional readiness",
            "not a replacement for the detailed implementation guidance below",
        ]:
            self.assertIn(phrase, self.adoption)
        self.assertNotIn("Step 1:", self.adoption)
        self.assertNotIn("Step 2:", self.adoption)
        self.assertNotIn("Step 3:", self.adoption)
        self.assertNotIn("Step 4:", self.adoption)
        self.assertIn('href="#migration-readiness"', self.adoption)
        self.assertIn('href="#authorization-readiness"', self.adoption)
        self.assertIn('href="#an-incremental-implementation-playbook"', self.adoption)
        self.assertIn('href="docs/adoption/patient-charter.md"', self.adoption)

    def test_every_named_public_anchor_still_exists(self):
        required = {
            "index.html": "your-care-should-not-fragment-because-the-software-does who-reference-architecture four-freedoms-one-goal what-makes-care-feel-fragmented four-questions-this-project-tries-to-answer a-different-kind-of-health-infrastructure start explore-the-proposed-ecosystem six-commitments use-this-with-an-ai-agent built-on-existing-foundations help-shape-the-next-iteration".split(),
            "adoption.html": "adoption-entry starting-points terminology-adoption-pathways five-programme-pathways transition transition-principles strangler-fig-overview data-first pattern-library migration-readiness authorization-readiness migration-assets dhcf organize-before-selecting-software modular-acquisition-packages migration-procurement authorization-procurement an-incremental-implementation-playbook".split(),
        }
        for page, anchors in required.items():
            targets = self.observation["fragment_targets_by_page"][page]
            for anchor in anchors:
                self.assertIn(anchor, targets, f"{page}#{anchor}")

    def test_before_after_measurements_show_required_improvements(self):
        def target(report, page, viewport, key):
            value = report["pages"][page][viewport]["targets"][key]
            return value[0] if isinstance(value, list) else value

        for viewport in [v["id"] for v in self.after["viewports"]]:
            self.assertEqual(self.after["pages"]["index.html"][viewport]["horizontal_overflow_px"], 0)
            self.assertEqual(self.after["pages"]["adoption.html"][viewport]["horizontal_overflow_px"], 0)
            after = target(self.after, "adoption.html", viewport, "adoption_starting_points")
            before = target(self.before, "adoption.html", viewport, "adoption_starting_points")
            self.assertLess(after["top_px"], before["top_px"])
            self.assertLess(
                target(self.after, "adoption.html", viewport, "strangler_fig_guidance")["top_px"],
                target(self.before, "adoption.html", viewport, "strangler_fig_guidance")["top_px"],
            )
            self.assertLess(
                target(self.after, "adoption.html", viewport, "data_first_guidance")["top_px"],
                target(self.before, "adoption.html", viewport, "data_first_guidance")["top_px"],
            )
        for viewport in ["desktop-1366x768", "laptop-1363x936", "mobile-390x844"]:
            primary = target(self.after, "index.html", viewport, "primary_calls_to_action")
            self.assertTrue(primary["fully_within_initial_viewport"])
            self.assertFalse(
                target(self.before, "index.html", viewport, "primary_calls_to_action")["fully_within_initial_viewport"]
            )
        tablet = target(self.after, "index.html", "tablet-768x1024", "primary_calls_to_action")
        self.assertTrue(tablet["fully_within_initial_viewport"])
        mobile_before = target(self.before, "index.html", "mobile-390x844", "primary_calls_to_action")
        mobile_after = target(self.after, "index.html", "mobile-390x844", "primary_calls_to_action")
        self.assertLess(mobile_after["top_px"], mobile_before["top_px"] * 0.8)
        self.assertIsNotNone(self.after["pages"]["adoption.html"]["desktop-1366x768"]["targets"]["adoption_entry"])
        self.assertIsNotNone(
            self.after["pages"]["adoption.html"]["desktop-1366x768"]["targets"]["adoption_entry_first_step"]
        )
        self.assertLess(
            target(self.after, "adoption.html", "desktop-1366x768", "adoption_entry_first_step")["top_px"],
            target(self.after, "adoption.html", "desktop-1366x768", "adoption_first_steps")["top_px"],
        )

    def test_images_and_screenshots_are_declared_at_each_viewport(self):
        for phase in ["before", "after"]:
            for page in ["index", "adoption"]:
                for viewport in [v["id"] for v in self.after["viewports"]]:
                    path = PHASE_DIR / "screenshots" / phase / f"{page}-{viewport}.png"
                    self.assertTrue(path.exists(), path)
                    self.assertGreater(path.stat().st_size, 10000)


if __name__ == "__main__":
    unittest.main()
