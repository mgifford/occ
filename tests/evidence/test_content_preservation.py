"""Regression checks for the Phase 0 public-content preservation manifest.

The manifest is a reviewed snapshot, not a permanent ban on maintenance.
Additions and existing-value changes are allowed. A deliberate removal or
identifier change must either update the manifest in the same reviewed change
or be listed under approved_removals (with a valid redirect for a removed page).
"""
import html
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from content_inventory import build_preservation_manifest  # noqa: E402


BASELINE_PATH = ROOT / "docs" / "content-design" / "preservation-manifest.json"


def _missing(baseline, current, key, approved):
    return (
        set(baseline.get(key, []))
        - set(current.get(key, []))
        - set(approved.get(key, []))
    )


class ContentPreservationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
        cls.current = build_preservation_manifest()
        cls.approved = cls.baseline.get("approved_removals") or {}

    def test_no_public_html_pages_removed(self):
        removed = _missing(self.baseline, self.current, "html_files", self.approved)
        redirects = self.baseline.get("redirects") or {}
        unresolved = sorted(
            page for page in removed
            if redirects.get(page) not in set(self.current["html_files"])
        )
        self.assertFalse(
            unresolved,
            f"Existing public HTML pages were removed without an approved redirect: {unresolved}",
        )

    def test_no_indexable_pages_removed(self):
        removed = _missing(
            self.baseline, self.current, "indexable_html_files", self.approved
        )
        self.assertFalse(
            removed,
            f"Existing indexable pages were removed: {sorted(removed)}",
        )

    def test_existing_deep_link_fragments_still_resolve(self):
        redirects = self.baseline.get("redirects") or {}
        approved = set(self.approved.get("fragments", []))
        missing = []
        for page, baseline_fragments in self.baseline["fragments_by_page"].items():
            target = page
            if page not in self.current["fragments_by_page"]:
                target = redirects.get(page)
                if target not in self.current["fragments_by_page"]:
                    continue
            current_fragments = set(self.current["fragments_by_page"].get(target, []))
            for fragment in baseline_fragments:
                if f"{page}#{fragment}" in approved:
                    continue
                if fragment not in current_fragments:
                    missing.append(f"{page}#{fragment}")
        self.assertFalse(
            missing,
            f"Existing meaningful fragments disappeared: {sorted(missing)[:20]}",
        )

    def test_existing_canonical_urls_are_unchanged(self):
        changed = {
            page: {"baseline": url, "current": self.current["canonical_urls"].get(page)}
            for page, url in self.baseline["canonical_urls"].items()
            if self.current["canonical_urls"].get(page) != url
        }
        self.assertFalse(changed, f"Existing canonical URLs changed or disappeared: {changed}")

    def test_stable_record_identifiers_and_locations_are_retained(self):
        removed = _missing(self.baseline, self.current, "record_ids", self.approved)
        self.assertFalse(
            removed,
            f"Existing structured record identifiers were removed: {sorted(removed)[:30]}",
        )
        moved = {
            record: {
                "baseline": url,
                "current": self.current["record_urls"].get(record),
            }
            for record, url in self.baseline["record_urls"].items()
            if self.current["record_urls"].get(record) not in (None, url)
        }
        self.assertFalse(
            moved,
            f"Existing record URLs changed or disappeared: {dict(list(moved.items())[:10])}",
        )

    def test_baseline_records_remain_searchable_and_in_the_graph(self):
        searchable = set(self.current["search_document_ids"])
        indexed = set(self.baseline["record_ids"])
        removed_from_search = sorted(indexed - searchable)
        self.assertFalse(
            removed_from_search,
            f"Existing records are no longer discoverable through the search index: {removed_from_search[:30]}",
        )
        removed_search_documents = _missing(
            self.baseline, self.current, "search_document_ids", self.approved
        )
        self.assertFalse(
            removed_search_documents,
            f"Existing search-index documents were removed: {sorted(removed_search_documents)[:30]}",
        )

    def test_existing_records_are_not_orphaned(self):
        became_orphaned = (
            set(self.baseline.get("linked_record_ids", []))
            - set(self.current.get("linked_record_ids", []))
            - set(self.approved.get("linked_record_ids", []))
        )
        self.assertFalse(
            became_orphaned,
            "Existing records lost all recorded relationships: "
            f"{sorted(became_orphaned)[:30]}",
        )

    def test_relationship_edges_are_retained(self):
        removed = _missing(
            self.baseline, self.current, "relationship_edges", self.approved
        )
        self.assertFalse(
            removed,
            f"Existing relationships between structured records disappeared: {sorted(removed)[:12]}",
        )

    def test_evidence_status_and_limitations_are_not_weakened(self):
        lost = []
        for record, baseline_qualifications in self.baseline["qualifications"].items():
            current_qualifications = self.current["qualifications"].get(record, {})
            for key, value in baseline_qualifications.items():
                current_value = current_qualifications.get(key)
                if isinstance(value, list):
                    for item in value:
                        if item not in (current_value or []):
                            lost.append(f"{record}:{key}: {str(item)[:120]}")
                elif current_value != value:
                    lost.append(f"{record}:{key}: {str(value)[:120]}")
        self.assertFalse(
            lost,
            "Record evidence status or a limitation changed without a reviewed "
            f"manifest update: {sorted(lost)[:20]}",
        )

    def test_public_json_and_api_operations_are_retained(self):
        removed_files = _missing(
            self.baseline, self.current, "api_files", self.approved
        )
        self.assertFalse(
            removed_files,
            f"Existing public JSON files were removed: {sorted(removed_files)}",
        )
        removed_links = _missing(
            self.baseline, self.current, "linked_json_files", self.approved
        )
        self.assertFalse(
            removed_links,
            f"Existing JSON files linked from public pages were removed: {sorted(removed_links)}",
        )
        removed_operations = _missing(
            self.baseline, self.current, "openapi_operations", self.approved
        )
        self.assertFalse(
            removed_operations,
            f"Existing OpenAPI operations were removed: {sorted(removed_operations)}",
        )

    def test_mcp_resources_and_tools_are_retained(self):
        removed_resources = _missing(
            self.baseline, self.current, "mcp_resources", self.approved
        )
        removed_tools = _missing(
            self.baseline, self.current, "mcp_tools", self.approved
        )
        self.assertFalse(
            removed_resources,
            f"Existing MCP resource identifiers were removed: {sorted(removed_resources)}",
        )
        self.assertFalse(
            removed_tools,
            f"Existing MCP tools were removed: {sorted(removed_tools)}",
        )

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
            plain = re.sub(
                r"\s+", "", html.unescape(re.sub(r"<[^>]+>", " ", text))
            )
            if wrong in plain:
                offenders.append(page)
        self.assertFalse(
            offenders,
            f"Generated pages still confuse WHO SMART Guidelines with SMART on FHIR: {offenders}",
        )


if __name__ == "__main__":
    unittest.main()
