"""Official-source data in the glossary."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from validate_catalogue import glossary_kind_errors, glossary_source_errors  # noqa: E402

GOOD = {"url": "https://loinc.org/", "checked_at": "2026-12-29", "check_result": "reachable"}


class GlossarySources(unittest.TestCase):
    def errors(self, **changes):
        return glossary_source_errors({"id": "x", "official_source": {**GOOD, **changes}})

    def test_valid_and_absent_sources_pass(self):
        self.assertEqual(self.errors(), [])
        self.assertEqual(glossary_source_errors({"id": "x"}), [])

    def test_bad_values_are_rejected(self):
        for change in ({"url": "http://loinc.org/"}, {"url": "https://loinc.org"}, {"label": " "},
                       {"checked_at": "today"}, {"check_result": "ok"}, {"extra": 1}):
            with self.subTest(change=change):
                self.assertEqual(len(self.errors(**change)), 1)

    def test_non_object_sources_are_rejected(self):
        for value in (None, "", "https://loinc.org/"):
            with self.subTest(value=value):
                self.assertEqual(len(glossary_source_errors({"id": "x", "official_source": value})), 1)

    def test_only_names_may_omit_the_expansion(self):
        name = {"id": "x", "kind": "name", "auto": False}
        self.assertEqual(glossary_kind_errors({"id": "x", "expansion": "Long form"}), [])
        self.assertEqual(glossary_kind_errors(name), [])
        for bad in ({"id": "x"}, {**name, "kind": "acronym"}, {**name, "auto": True},
                    {**name, "expansion": "Long form"}):
            with self.subTest(bad=bad):
                self.assertEqual(len(glossary_kind_errors(bad)), 1)

    def test_each_source_url_belongs_to_one_entry(self):
        entries = json.loads((ROOT / "data/glossary.json").read_text(encoding="utf-8"))["entries"]
        urls = [e["official_source"]["url"] for e in entries if "official_source" in e]
        self.assertTrue(urls)
        self.assertEqual(len(urls), len(set(urls)))
