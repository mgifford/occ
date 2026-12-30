"""Link rules: generated source links and external-link identification."""
import json
import re
import sys
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from glossary import define_first_use  # noqa: E402
from links import add_source_links, is_external, mark_external, normal_url  # noqa: E402

LOINC = {"id": "loinc", "term": "LOINC", "expansion": "Logical Observation Identifiers Names and Codes",
         "official_source": {"url": "https://loinc.org/"}}
SMART = {"id": "smart", "term": "SMART", "expansion": "Sub", "do_not_expand_before": ["Guidelines"],
         "official_source": {"url": "https://smarthealthit.org/"}}
NAME = {"id": "openehr", "term": "openEHR", "kind": "name", "auto": False,
        "official_source": {"url": "https://openehr.org/"}}
SOURCE = 'class="source-link"'


def render(body, entries=(LOINC,)):
    return mark_external(add_source_links(define_first_use(body, "", list(entries)), list(entries)))


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.nested, self.open, self.stack, self.misplaced = [], 0, None, [], 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a":
            self.nested += self.open is not None
            self.open = {"href": attrs.get("href", ""), "class": attrs.get("class", ""), "icons": 0,
                         "text": "", "target": "target" in attrs, "label": "aria-label" in attrs}
            self.links.append(self.open)
            if "source-link" in self.open["class"]:
                self.misplaced += bool({"h1", "h2", "h3", "h4", "nav", "th", "caption", "figcaption",
                                        "button", "summary", "code", "pre"} & set(self.stack))
        if tag == "svg" and self.open and attrs.get("aria-label") == "external site":
            self.open["icons"] += 1
        if tag not in {"br", "img", "input", "meta", "link", "hr", "use", "path"}:
            self.stack.append(tag)

    def handle_data(self, data):
        if self.open:
            self.open["text"] += data

    def handle_endtag(self, tag):
        if tag == "a":
            self.open = None
        if tag in self.stack:
            while self.stack.pop() != tag:
                pass


class LinkRules(unittest.TestCase):
    def test_a_name_gets_a_source_but_no_expansion_or_glossary_link(self):
        out = render("<p>An openEHR record.</p><p>More openEHR.</p>", (NAME,))
        self.assertTrue(out.startswith('<p>An openEHR [<a class="source-link" href="https://openehr.org/">'))
        self.assertEqual(out.count(SOURCE), 1)
        self.assertNotIn("glossary.html", out)

    def test_diagram_labels_get_no_source_link(self):
        out = render('<div class="diagram-block"><strong>openEHR</strong></div><p>Uses openEHR.</p>', (NAME,))
        self.assertIn("<strong>openEHR</strong>", out)
        self.assertEqual(out.count(SOURCE), 1)

    def test_a_possessive_is_not_split(self):
        for mark in ("\u2019", "'", "&#x27;"):
            with self.subTest(mark=mark):
                self.assertIn(f"openEHR{mark}s [<a", render(f"<p>Use openEHR{mark}s models.</p>", (NAME,)))

    def test_first_mention_keeps_glossary_link_and_adds_one_source(self):
        out = render("<p>LOINC codes.</p><p>LOINC again.</p>")
        self.assertIn('(<a class="glossary-term" href="glossary.html#loinc">LOINC</a>) [<a class="source-link"', out)
        self.assertEqual(out.count(SOURCE), 1)
        self.assertIn("<p>LOINC again.</p>", out)

    def test_excluded_elements_use_the_next_body_mention(self):
        for tag in ("h2", "th", "caption", "figcaption", "button", "code", "nav", "summary", "svg"):
            with self.subTest(tag=tag):
                out = render(f"<{tag}>LOINC</{tag}><p>Uses LOINC.</p>")
                self.assertNotIn(SOURCE, out.split(f"</{tag}>")[0])
                self.assertEqual(out.split(f"</{tag}>")[1].count(SOURCE), 1)

    def test_existing_author_links_are_not_duplicated(self):
        author = '<a href="https://www.loinc.org">LOINC site</a>'
        for body in (f"<p>{author}</p><p>LOINC</p>", f"<ul><li>LOINC, see {author}</li></ul>"):
            self.assertNotIn(SOURCE, render(body))
        self.assertIn(SOURCE, render(f"<p>LOINC</p><p>{author}</p>"))
        self.assertIn(SOURCE, render('<p><a href="https://loinc.org/license/">licence</a> for LOINC</p>'))

    def test_longer_programme_name_is_not_the_acronym(self):
        self.assertNotIn(SOURCE, add_source_links("<p>SMART Guidelines</p>", [SMART]))

    def test_mention_inside_a_longer_name_is_passed_over(self):
        for name in ("LOINC FHIR server", "LOINC 2.2", "LOINC v2", "LOINC/UCUM"):
            with self.subTest(name=name):
                out = render(f"<p>{name}.</p><p>Uses LOINC codes.</p>")
                self.assertNotIn(SOURCE, out.split("</p>")[0])
                self.assertEqual(out.count(SOURCE), 1)

    def test_software_records_get_no_generated_source_link(self):
        out = render('<article class="card software-card"><p>LOINC codes</p></article><p>LOINC codes</p>')
        self.assertEqual(out.split("</article>")[0].count(SOURCE), 0)
        self.assertEqual(out.count(SOURCE), 1)

    def test_external_rule(self):
        for url in ("https://loinc.org/", "http://a.test", "https://mgifford.github.io/oln/",
                    "https://mgifford.github.io/occasion/", "https://github.com/mgifford/occ"):
            self.assertTrue(is_external(url), url)
        for url in ("glossary.html#loinc", "https://mgifford.github.io/occ/", "mailto:a@b.test", "#x"):
            self.assertFalse(is_external(url), url)

    def test_accessible_name_separates_destination_and_icon(self):
        self.assertIn('.org <svg class="ext-icon"', render('<p>LOINC</p>'))

    def test_marking_twice_changes_nothing(self):
        once = render('<p>LOINC <a href="https://a.test/x?a=1&amp;b=2">A &amp; B</a></p>')
        self.assertEqual(mark_external(once), once)
        self.assertEqual(once.count('aria-label="external site"'), 2)


class GeneratedPages(unittest.TestCase):
    PAGES = sorted(ROOT.glob("*.html")) + sorted((ROOT / "journeys").glob("*.html"))

    def test_pages(self):
        for page in self.PAGES:
            with self.subTest(page=page.name):
                parser = Anchors()
                parser.feed(page.read_text(encoding="utf-8"))
                self.assertEqual(parser.nested, 0)
                self.assertEqual(parser.misplaced, 0)
                for a in parser.links:
                    self.assertEqual(a["icons"], int(is_external(a["href"])), a)
                    self.assertFalse(a["target"], a)
                    # An aria-label would replace the icon's text alternative.
                    self.assertFalse(a["icons"] and a["label"], a)
                sources = Counter(normal_url(a["href"]) for a in parser.links if "source-link" in a["class"])
                self.assertLessEqual(max(sources.values(), default=0), 1)
                self.assertNotIn("&lt;a ", page.read_text(encoding="utf-8"))

    def test_software_table_links_name_their_subject(self):
        parser = Anchors()
        parser.feed((ROOT / "software.html").read_text(encoding="utf-8"))
        names = {}
        for a in parser.links:
            text = " ".join(a["text"].split())
            if a["icons"] and text.startswith(("Yes", "Visit", "DPG", "OHS", "Registered")):
                self.assertGreater(len(text), 6, a)
                names.setdefault(text, set()).add(a["href"])
        self.assertGreater(len(names), 100)
        self.assertEqual({t: h for t, h in names.items() if len(h) > 1}, {})

    def test_glossary_entries_and_anchor(self):
        text = (ROOT / "glossary.html").read_text(encoding="utf-8")
        self.assertEqual(text.count('id="loinc"'), 1)
        entries = json.loads((ROOT / "data/glossary.json").read_text())["entries"]
        self.assertEqual(text.count(SOURCE), sum("official_source" in e for e in entries))
        journey = (ROOT / "journeys/laboratory-result.html").read_text(encoding="utf-8")
        self.assertIn('href="../glossary.html#loinc"', journey)


if __name__ == "__main__":
    unittest.main()
