"""Independent structural checks for the Phase 1D.1 Adoption page-navigation pilot."""
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from content_preservation import Element, parse_dom  # noqa: E402


ADOPTION = ROOT / "adoption.html"

EXPECTED_SECTIONS = [
    ("adoption-entry", "Find a useful place to begin"),
    ("starting-points", "Three ways to begin"),
    ("first-step-pathway", "A practical first-step pathway"),
    ("strangler-fig-overview", "Keep what works, and replace only what needs to change"),
    ("data-first", "Data-first modernization: another entry point"),
    ("illustrative-starting-point", "What a first increment could look like"),
    ("what-to-investigate-first", "What should our organization investigate first?"),
    ("transition", "A practical transition alongside existing systems"),
    ("transition-principles", "Transition principles"),
    ("terminology-adoption-pathways", "Terminology adoption pathways"),
    ("five-programme-pathways", "Five programme pathways"),
    ("pattern-library", "Transition pattern library"),
    ("migration-readiness", "Migration readiness is an institutional capability"),
    ("authorization-readiness", "Institutional readiness for patient-centred authorization"),
    ("migration-assets", "Reusable migration assets as shared infrastructure"),
    ("dhcf", "Institutional stewardship and the Digital Health Commons Forum"),
    ("organize-before-selecting-software", "Organize before selecting software"),
    ("modular-acquisition-packages", "Modular acquisition packages"),
    ("migration-procurement", "Migration procurement packages"),
    ("authorization-procurement", "Procurement requirements for patient-centred authorization"),
    ("govstack-procurement-evidence", "GovStack procurement evidence: Wallet and Document Management"),
    ("an-incremental-implementation-playbook", "An incremental implementation playbook"),
    ("clinical-leadership-and-the-national-strategy", "Clinical leadership and the national strategy"),
    ("require-patient-experience-evidence", "Require patient experience evidence"),
    ("supplier-stewardship-require-continuing-evidence", "Supplier stewardship: require continuing evidence"),
    ("further-procurement-resources", "Further procurement resources"),
]
PRIMARY = [
    ("Find a starting point", "starting-points"),
    ("Follow the four-step pathway", "first-step-pathway"),
]
TOPICS = [
    ("See an incremental transition", "transition"),
    ("Explore the Strangler Fig approach", "strangler-fig-overview"),
    ("Explore data-first modernization", "data-first"),
    ("Assess institutional readiness", "migration-readiness"),
    ("Plan procurement", "modular-acquisition-packages"),
    ("Prepare for implementation", "an-incremental-implementation-playbook"),
]
CONTEXT_LINKS = {
    ("architecture.html#standards-and-their-responsibilities", "Understand how the standards fit together"),
    ("assurance.html#migration-assurance", "Review migration assurance"),
    ("building-blocks.html", "Understand capabilities"),
    ("software.html#software-filters", "Explore candidate software"),
    ("assurance.html#evidence-strength", "Review evidence strength"),
    ("journeys.html", "Explore patient journeys"),
}


def walk(node):
    yield node
    for child in node.children:
        if isinstance(child, Element):
            yield from walk(child)


def classes(node):
    return set(node.attrs.get("class", "").split())


def text(node):
    return "".join(child if isinstance(child, str) else text(child) for child in node.children).strip()


def by_class(root, tag, class_name):
    return [node for node in walk(root) if node.tag == tag and class_name in classes(node)]


def links_in(node):
    return [(text(link), link.attrs.get("href", "")) for link in walk(node) if link.tag == "a"]


class PhaseOneD1AdoptionNavigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = ADOPTION.read_text(encoding="utf-8")
        cls.doc = parse_dom(cls.html)
        cls.main = next(node for node in walk(cls.doc) if node.tag == "main")
        cls.sections = [child for child in cls.main.children if isinstance(child, Element) and child.tag == "section"]
        cls.nav = next(
            node for node in walk(cls.doc)
            if node.tag == "nav" and node.attrs.get("aria-label") == "On this page"
        )
        cls.details = next(node for node in walk(cls.nav) if node.tag == "details")
        cls.all_list = by_class(cls.nav, "ul", "page-contents-all")[0]

    def test_one_distinct_local_navigation_landmark_contains_the_pilot(self):
        local_navs = [
            node for node in walk(self.doc)
            if node.tag == "nav" and node.attrs.get("aria-label") == "On this page"
        ]
        self.assertEqual(len(local_navs), 1)
        self.assertIn("page-contents", classes(self.nav))
        self.assertEqual(self.nav.attrs.get("id"), "adoption-contents")
        self.assertNotIn("data-pagefind-ignore", self.nav.attrs)
        self.assertIn("data-pagefind-ignore", self.all_list.attrs)
        self.assertIn(self.nav, list(walk(self.sections[0])))

    def test_complete_contents_list_matches_every_major_h2_in_document_order(self):
        actual_sections = []
        for section in self.sections:
            heading = next(node for node in walk(section) if node.tag == "h2")
            actual_sections.append((section.attrs.get("id"), text(heading)))
        self.assertEqual(actual_sections, EXPECTED_SECTIONS)
        self.assertEqual(len(actual_sections), 26)
        rows = links_in(self.all_list)
        self.assertEqual(rows, [(heading, f"#{section_id}") for section_id, heading in EXPECTED_SECTIONS])
        self.assertEqual(len(rows), 26)
        self.assertEqual(len({href for _, href in rows}), 26)

    def test_every_contents_target_resolves_to_one_existing_element(self):
        ids = Counter(node.attrs.get("id") for node in walk(self.doc) if node.attrs.get("id"))
        for _, href in links_in(self.all_list) + links_in(self.nav):
            if href.startswith("#"):
                self.assertEqual(ids[href[1:]], 1, href)

    def test_primary_and_topic_shortcuts_are_exact_and_old_five_are_preserved(self):
        primary = links_in(by_class(self.nav, "ul", "page-contents-primary")[0])
        topics = links_in(by_class(self.nav, "ul", "page-contents-topics")[0])
        self.assertEqual(primary, [(label, f"#{target}") for label, target in PRIMARY])
        self.assertEqual(topics, [(label, f"#{target}") for label, target in TOPICS])
        self.assertEqual(primary + topics[:3], [
            ("Find a starting point", "#starting-points"),
            ("Follow the four-step pathway", "#first-step-pathway"),
            ("See an incremental transition", "#transition"),
            ("Explore the Strangler Fig approach", "#strangler-fig-overview"),
            ("Explore data-first modernization", "#data-first"),
        ])

    def test_details_is_native_closed_and_has_no_redundant_aria_expanded(self):
        self.assertNotIn("open", self.details.attrs)
        summary = next(node for node in walk(self.details) if node.tag == "summary")
        self.assertEqual(text(summary), "More topics and all sections")
        self.assertNotIn("aria-expanded", summary.attrs)
        self.assertNotIn("role", self.details.attrs)

    def test_pagefind_keeps_the_five_pre_existing_shortcut_labels_indexable(self):
        def unignored_anchors(node, ignored=False):
            ignored = ignored or "data-pagefind-ignore" in node.attrs
            found = []
            if node.tag == "a" and not ignored:
                found.append(text(node))
            for child in node.children:
                if isinstance(child, Element):
                    found.extend(unignored_anchors(child, ignored))
            return found

        self.assertEqual(unignored_anchors(self.nav), [
            "Find a starting point",
            "Follow the four-step pathway",
            "See an incremental transition",
            "Explore the Strangler Fig approach",
            "Explore data-first modernization",
        ])
        self.assertIn("data-pagefind-ignore", self.all_list.attrs)

    def test_contextual_guidance_uses_existing_valid_destinations(self):
        asides = by_class(self.doc, "aside", "related-guidance")
        self.assertEqual(len(asides), 3)
        found = set()
        for aside in asides:
            self.assertIn("data-pagefind-ignore", aside.attrs)
            label_id = aside.attrs.get("aria-labelledby")
            self.assertTrue(label_id)
            self.assertTrue(any(node.attrs.get("id") == label_id for node in walk(aside)))
            for _, href in links_in(aside):
                found.add(href)
                filename, _, fragment = href.partition("#")
                page = ROOT / filename
                self.assertTrue(page.is_file(), href)
                if fragment:
                    target = parse_dom(page.read_text(encoding="utf-8"))
                    self.assertEqual(
                        sum(1 for node in walk(target) if node.attrs.get("id") == fragment), 1, href
                    )
        self.assertEqual(found, {href for href, _ in CONTEXT_LINKS})
        labels = {label for label, _ in links_in(asides[0])}
        self.assertTrue(labels <= {label for _, label in CONTEXT_LINKS})

    def test_only_adoption_receives_the_local_page_contents(self):
        pages = sorted(
            path.relative_to(ROOT).as_posix()
            for path in [*ROOT.glob("*.html"), *(ROOT / "journeys").glob("*.html")]
        )
        containing = [page for page in pages if 'class="page-contents"' in (ROOT / page).read_text(encoding="utf-8")]
        self.assertEqual(containing, ["adoption.html"])

    def test_helper_is_generic_and_no_adoption_only_copy_is_present(self):
        source = (ROOT / "tools" / "build.py").read_text(encoding="utf-8")
        self.assertIn("def render_page_contents(", source)
        self.assertIn("def render_section_links(", source)
        self.assertIn("def section_navigation_items(", source)
        self.assertNotIn("def adoption_page_contents(", source)
        self.assertIn("render_page_contents(\n    'adoption-contents',", source)

    def test_adoption_heading_and_breadcrumb_are_unchanged(self):
        h1 = next(node for node in walk(self.doc) if node.tag == "h1")
        self.assertEqual(text(h1), "Modernize one useful service at a time.")
        crumb = next(node for node in walk(self.doc) if node.tag == "p" and "crumb" in classes(node))
        self.assertEqual(" ".join(text(crumb).split()), "Home / Adoption")

    def test_review_state_points_to_the_exact_promoted_approved_comparison(self):
        review = json.loads((ROOT / "docs/content-design/phase-1d1-adoption-navigation/review-state.json").read_text())
        snapshot = json.loads((ROOT / "docs/content-design" / review["comparison_snapshot"]).read_text())
        observation = json.loads((ROOT / "docs/content-design" / review["observation_snapshot"]).read_text())
        self.assertEqual(review["observation_sha256"], snapshot["observation_sha256"])
        self.assertEqual(review["observation_sha256"], observation["observation_sha256"])
        self.assertEqual(review["comparison_summary"], {
            key: snapshot["summary"][key]
            for key in ("added", "modified", "removed", "relocated", "requires_review")
        })
        decisions = json.loads((ROOT / "docs/content-design" / review["decision_archive"]).read_text())["decisions"]
        accepted = [item for item in decisions if item.get("decision") == "accepted"]
        self.assertTrue(review["review_decision_recorded"])
        self.assertTrue(review["baseline_promoted"])
        self.assertEqual(review["promoted_baseline_id"], "occ-preservation-2026-12-21-phase-1d1-adoption-navigation")
        # The active baseline may later advance after another reviewed promotion. This
        # historical review still points to the archived snapshot it actually promoted.
        archived = json.loads((ROOT / "docs/content-design" / "preservation-baselines"
                               / (review["promoted_baseline_id"] + ".json")).read_text())
        self.assertEqual(review["promoted_baseline_id"], archived["baseline_id"])
        active = json.loads((ROOT / "docs/content-design/preservation-review-decisions.json").read_text())
        self.assertEqual(active["decisions"], [])
        self.assertEqual(review["review_decision"]["id"], accepted[0]["id"])
        self.assertEqual(accepted[0]["observation_sha256"], review["observation_sha256"])
        self.assertEqual(accepted[0]["comparison_sha256"], review["comparison_sha256"])
        self.assertEqual(accepted[0]["approved_by"], "Mike Gifford")
        self.assertEqual(review["baseline_id"], "occ-preservation-2026-12-21-snowstorm-xroad")
        self.assertEqual(review["starting_main_commit"], "9efa24a1e65a7fe66a2f4ef30241c2369b06859a")
        self.assertEqual(review["merged_main_commit"], "2c2c29af")
        self.assertEqual(
            review["baseline_observation_sha256"],
            "48726cdf58ab0e0ee45e0b9be4a9d1cbe0708811cfedf724bc6b3b5118edaa91",
        )


if __name__ == "__main__":
    unittest.main()
