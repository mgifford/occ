"""Static contract checks for the Phase 1C hierarchical navigation."""
import ast
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from content_preservation import Element, parse_dom  # noqa: E402


EXPECTED = [
    ("Vision", "index.html"),
    ("Patient journeys", "journeys.html"),
    ("Glossary", "glossary.html"),
    ("Community", "community.html"),
    ("Get started", "adoption.html"),
    ("Architecture overview", "architecture.html"),
    ("Building blocks", "building-blocks.html"),
    ("WHO DPI-H alignment", "who-dpi-h.html"),
    ("Software catalogue", "software.html"),
    ("Organizations", "organizations.html"),
    ("Sandbox", "sandbox.html"),
    ("Research", "research.html"),
    ("Assurance", "assurance.html"),
    ("Gaps and opportunities", "gaps.html"),
    ("Search", "search.html"),
]


def walk(node):
    yield node
    for child in node.children:
        if isinstance(child, Element):
            yield from walk(child)


def classes(node):
    return set(node.attrs.get("class", "").split())


def text(node):
    return "".join(child if isinstance(child, str) else text(child) for child in node.children)


def nav_element(page):
    return next(
        node for node in walk(parse_dom(page))
        if node.tag == "nav" and node.attrs.get("aria-label") == "Main navigation"
    )


class PhaseOneCNavigationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build_source = (ROOT / "tools" / "build.py").read_text(encoding="utf-8")
        cls.index = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.journey = (ROOT / "journeys" / "community-clinic.html").read_text(encoding="utf-8")
        cls.search = (ROOT / "search.html").read_text(encoding="utf-8")
        cls.css = (ROOT / "assets" / "site.css").read_text(encoding="utf-8")
        tree = ast.parse(cls.build_source)
        assignment = next(
            node for node in tree.body
            if isinstance(node, ast.Assign)
            and any(getattr(target, "id", None) == "NAVIGATION" for target in node.targets)
        )
        cls.navigation = ast.literal_eval(assignment.value)

    def test_single_structured_configuration_covers_all_15_destinations(self):
        self.assertEqual(len(self.navigation), 6)
        groups = [item for item in self.navigation if item.get("children")]
        direct = [item for item in self.navigation if item.get("children") is None]
        self.assertEqual(len(groups), 4)
        self.assertEqual([item["label"] for item in groups],
                         ["Understand OCC", "Architecture", "Software & tools", "Research & evidence"])
        self.assertEqual([item["id"] for item in direct], ["get-started", "search"])
        self.assertEqual(direct[0]["label"], "Get started")
        self.assertEqual(direct[0]["path"], "adoption.html")
        self.assertTrue(direct[1].get("search"))
        flattened = [
            (child["label"], child["path"])
            for group in groups
            for child in group["children"]
        ]
        flattened.insert(4, (direct[0]["label"], direct[0]["path"]))
        flattened.append((direct[1]["label"], direct[1]["path"]))
        self.assertEqual(flattened, EXPECTED)
        self.assertEqual(len(flattened), len(set(path for _, path in flattened)))
        self.assertNotIn("\nNAV = [", self.build_source)
        for label, path in flattened:
            self.assertTrue((ROOT / path).is_file(), path)
        self.assertTrue(all(re.fullmatch(r"[a-z0-9-]+", item["id"]) for item in self.navigation))

    def test_index_navigation_has_four_disclosure_buttons_and_one_direct_get_started(self):
        nav = nav_element(self.index)
        children = [child for child in nav.children if isinstance(child, Element)]
        self.assertEqual([child.tag for child in children], ["button", "ul", "a"])
        self.assertIn("nav-menu-toggle", classes(children[0]))
        self.assertIn("nav-search", classes(children[2]))
        top = [child for child in children[1].children if isinstance(child, Element)]
        self.assertEqual(len(top), 5)
        # The group button is nested inside its top-level list item.
        toggles = [
            node for item in top for node in item.children
            if isinstance(node, Element) and node.tag == "button"
        ]
        self.assertEqual(len(toggles), 4)
        self.assertTrue(all(toggle.attrs.get("type") == "button" for toggle in toggles))
        self.assertTrue(all("nav-toggle" in classes(toggle) for toggle in toggles))
        self.assertTrue(all("hidden" in toggle.attrs for toggle in toggles))
        self.assertTrue(all(toggle.attrs.get("aria-expanded") == "false" for toggle in toggles))
        ids = {node.attrs.get("id") for node in walk(parse_dom(self.index)) if node.attrs.get("id")}
        submenus = [node for node in walk(nav) if "nav-submenu" in classes(node)]
        self.assertEqual(len(submenus), 4)
        self.assertEqual({submenu.attrs["id"] for submenu in submenus},
                         {toggle.attrs["aria-controls"] for toggle in toggles})
        self.assertTrue({toggle.attrs["aria-controls"] for toggle in toggles} <= ids)
        self.assertTrue(all("hidden" not in submenu.attrs for submenu in submenus))
        menu = children[0]
        self.assertIn("hidden", menu.attrs)
        self.assertEqual(menu.attrs["aria-controls"], children[1].attrs["id"])
        self.assertEqual(menu.attrs["aria-expanded"], "false")
        self.assertEqual(children[2].attrs["data-nav-label"], "Search")
        self.assertTrue(all("role" not in toggle.attrs for toggle in toggles))
        self.assertNotIn('role="menu"', self.index)
        self.assertNotIn('role="menubar"', self.index)
        positive_tabindex = []
        for node in walk(nav):
            value = node.attrs.get("tabindex")
            if value is not None and value.lstrip("+-").isdigit() and int(value) > 0:
                positive_tabindex.append(value)
        self.assertEqual(positive_tabindex, [])

    def test_index_current_page_is_on_the_vision_link_not_the_group_button(self):
        nav = nav_element(self.index)
        current = [node for node in walk(nav) if node.attrs.get("aria-current") == "page"]
        self.assertEqual([text(node).strip() for node in current], ["Vision"])
        buttons = [node for node in walk(nav) if node.tag == "button"]
        self.assertTrue(all("aria-current" not in button.attrs for button in buttons))
        self.assertTrue(any("nav-group--current" in classes(node) for node in walk(nav) if node.tag == "li"))

    def test_nested_journey_uses_root_relative_paths_and_section_current_state(self):
        nav = nav_element(self.journey)
        links = [node for node in walk(nav) if node.tag == "a"]
        self.assertEqual(len(links), 15)
        self.assertTrue(all(link.attrs["href"].startswith("../") for link in links))
        self.assertEqual([link.attrs["aria-current"] for link in links if link.attrs.get("aria-current")],
                         ["true"])
        journey_link = next(link for link in links if link.attrs.get("data-nav-label") == "Patient journeys")
        self.assertEqual(journey_link.attrs["href"], "../journeys.html")
        self.assertEqual(journey_link.attrs["aria-current"], "true")
        self.assertFalse(any(link.attrs.get("aria-current") == "page" for link in links))
        self.assertTrue(any("nav-group--current" in classes(node) for node in walk(nav) if node.tag == "li"))

    def test_search_link_is_current_only_on_search_page(self):
        nav = nav_element(self.search)
        search = next(node for node in walk(nav) if node.attrs.get("data-nav-label") == "Search")
        self.assertEqual(search.attrs.get("aria-current"), "page")
        current = [node for node in walk(nav) if node.attrs.get("aria-current") == "page"]
        self.assertEqual(current, [search])

    def test_script_and_scoped_css_are_in_the_canonical_shell(self):
        self.assertIn('<script src="assets/navigation.js" defer></script>', self.index)
        self.assertIn("nav--enhanced", self.css)
        self.assertIn(".nav--enhanced .nav-toggle[aria-expanded=\"true\"] + .nav-submenu", self.css)
        self.assertIn("@media (max-width: 1199px)", self.css)

    def test_review_state_matches_its_archived_comparison_and_observation(self):
        phase = ROOT / "docs" / "content-design" / "phase-1c-navigation"
        state = json.loads((phase / "review-state.json").read_text(encoding="utf-8"))
        snapshot = json.loads(
            (ROOT / "docs" / "content-design" / state["comparison_snapshot"]).read_text(encoding="utf-8")
        )
        observation = json.loads(
            (ROOT / "docs" / "content-design" / state["observation_snapshot"]).read_text(encoding="utf-8")
        )
        self.assertEqual(state["observation_sha256"], snapshot["observation_sha256"])
        self.assertEqual(state["observation_sha256"], observation["observation_sha256"])
        self.assertEqual(state["comparison_summary"], {
            key: snapshot["summary"][key]
            for key in ("added", "modified", "removed", "relocated", "requires_review")
        })


if __name__ == "__main__":
    unittest.main()
