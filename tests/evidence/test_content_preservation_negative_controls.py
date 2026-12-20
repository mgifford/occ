"""Negative controls for the Phase 0.1 preservation observation and gate.

Every mutation happens to an in-memory copy, or to a temporary directory. The
published site and canonical data are never modified by these tests.
"""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import content_preservation as cp  # noqa: E402


BASELINE_PATH = ROOT / "docs" / "content-design" / "preservation-baseline.json"


class NegativeControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))

    def mutated(self):
        return copy.deepcopy(self.baseline)

    def compare(self, current):
        return cp.compare_observations(self.baseline, current)

    def test_removed_prose_is_detected_while_its_section_id_remains(self):
        current = self.mutated()
        section = next(
            section for section in current["content_sections"]
            if section["key"] == "adoption.html#starting-points"
        )
        index = next(
            index for index, block in enumerate(section["blocks"])
            if block["kind"] == "p" and block.get("words", 0) > 10
        )
        removed = section["blocks"].pop(index)
        comparison = self.compare(current)
        self.assertTrue(any(
            item["change"] == "removed" and item["category"] == "prose"
            and removed["sha256"] == item.get("sha256")
            for item in comparison["changes"]
        ))
        self.assertIn("starting-points", current["fragment_targets_by_page"]["adoption.html"])
        self.assertNotIn("removed", {
            item["change"] for item in comparison["changes"]
            if item["category"] == "anchor"
        })

    def test_removed_table_row_is_detected(self):
        current = self.mutated()
        table = next(table for table in current["tables"] if len(table["rows"]) > 2)
        removed = table["rows"].pop(1)
        comparison = self.compare(current)
        self.assertTrue(any(
            item["change"] == "removed" and item["category"] == "table-row"
            and item.get("before") == removed.get("excerpt")
            for item in comparison["changes"]
        ))

    def test_removed_evidence_limitation_is_detected(self):
        current = self.mutated()
        record = "governance:standard-openehr"
        path = "fields.offline_limitations"
        self.assertIn(path, current["qualifications"][record])
        del current["structured_fields"][record][path]
        del current["qualifications"][record][path]
        comparison = self.compare(current)
        self.assertTrue(any(
            item["change"] == "removed" and item["category"] == "qualification"
            and record in item["key"] and path in item["key"]
            for item in comparison["changes"]
        ))

    def test_removed_source_reference_is_detected(self):
        current = self.mutated()
        record = next(
            record for record, references in current["source_references"].items()
            if references
        )
        removed = current["source_references"][record].pop(0)
        comparison = self.compare(current)
        self.assertTrue(any(
            item["change"] == "removed" and item["category"] == "source-reference"
            and item.get("key", "").endswith(removed)
            for item in comparison["changes"]
        ))

    def test_removed_actual_anchor_is_detected_while_its_reference_remains(self):
        current = self.mutated()
        reference = next(
            reference for reference in current["fragment_references"]
            if reference["target"] in current["fragment_targets_by_page"]
            and reference["fragment"] in set(current["fragment_targets_by_page"][reference["target"]])
        )
        target = reference["target"]
        fragment = reference["fragment"]
        current["fragment_targets_by_page"][target].remove(fragment)
        current["fragments_by_page"][target].remove(fragment)
        comparison = self.compare(current)
        self.assertTrue(any(
            item["change"] == "removed" and item["category"] == "anchor"
            and item["key"] == f"{target}:{fragment}" for item in comparison["changes"]
        ))
        self.assertTrue(any(
            item["change"] == "added" and item["category"] == "broken-fragment-reference"
            and f"{reference['source']} -> {target}#{fragment}" == item["key"]
            for item in comparison["changes"]
        ))

    def test_changed_mcp_resource_destination_is_detected(self):
        current = self.mutated()
        uri = "occ://catalogue"
        current["mcp_resource_paths"][uri] = "data/gaps.json"
        current["mcp_resource_targets"][uri] = {
            "path": "data/gaps.json", "sha256": current["public_json_hashes"]["data/gaps.json"],
        }
        comparison = self.compare(current)
        self.assertTrue(any(
            item["change"] == "modified" and item["category"] == "mcp-resource-destination"
            and item["key"] == uri and item.get("after") == "data/gaps.json"
            for item in comparison["changes"]
        ))

    def test_removed_linked_document_is_detected(self):
        current = self.mutated()
        path = next(path for path in current["linked_resources"] if path.endswith(".md"))
        del current["linked_resources"][path]
        current["missing_linked_resources"] = sorted(set(current["missing_linked_resources"]) | {path})
        comparison = self.compare(current)
        self.assertTrue(any(
            item["change"] == "removed" and item["category"] == "linked-resource"
            and item["key"] == path for item in comparison["changes"]
        ))

    def test_attempted_baseline_replacement_is_rejected(self):
        replaced = self.mutated()
        replaced["artifact"] = "observation"
        replaced.pop("baseline_id", None)
        self.assertTrue(cp.validate_base_identity(replaced))

    def test_normal_observation_write_does_not_touch_the_baseline(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            baseline_copy = output / "preservation-baseline.json"
            baseline_copy.write_bytes(BASELINE_PATH.read_bytes())
            before = baseline_copy.read_bytes()
            cp.write_observation(ROOT, output)
            self.assertEqual(baseline_copy.read_bytes(), before)
            self.assertTrue((output / "preservation-observation.json").exists())
            self.assertTrue((output / "preservation-comparison.json").exists())

    def test_added_prose_is_an_addition_not_a_gate_failure(self):
        current = self.mutated()
        section = next(
            section for section in current["content_sections"]
            if section["key"] == "adoption.html#starting-points"
        )
        section["blocks"].append({
            "kind": "p", "sha256": "a" * 64, "words": 3,
            "excerpt": "A new, additional paragraph.",
        })
        comparison = self.compare(current)
        self.assertTrue(any(item["change"] == "added" and item["category"] == "prose"
                            for item in comparison["changes"]))
        self.assertFalse(any(item["requires_review"] for item in comparison["changes"]))

    def test_markup_formatting_change_does_not_change_observation(self):
        before = (
            "<main><section id='start'><h2>Starting points</h2>"
            "<p>Important <strong>patient safety</strong> guidance stays present.</p>"
            "</section></main>"
        )
        after = (
            "<main><section id='start'><h2> Starting   points </h2>"
            "<p>Important patient safety guidance stays present.</p>"
            "</section></main>"
        )
        before_sections = cp._observe_content("index.html", cp.parse_dom(before))[0]
        after_sections = cp._observe_content("index.html", cp.parse_dom(after))[0]
        self.assertEqual(before_sections, after_sections)

    def test_documented_editorial_correction_can_be_accepted_for_review(self):
        current = self.mutated()
        section = next(
            section for section in current["content_sections"]
            if section["key"] == "adoption.html#starting-points"
        )
        block = next(block for block in section["blocks"] if block["kind"] == "p")
        old_text = block["excerpt"]
        new_text = old_text + " [reviewed correction]"
        block["excerpt"] = new_text
        block["sha256"] = cp._sha256_text(cp.normalize_text(new_text))
        comparison = self.compare(current)
        self.assertTrue(comparison["requires_review"])
        self.assertTrue(cp.review_gate(comparison, [])["review_required"])
        self.assertTrue(cp.review_gate(comparison, [])["unreviewed"])
        decision = {
            "id": "fixture-editorial-correction",
            "decision": "accepted",
            "approved_by": "Fixture reviewer",
            "approved_on": "2026-12-20",
            "justification": "A documented editorial correction with review.",
            "observation_sha256": cp.observation_digest(current),
        }
        self.assertFalse(cp.review_gate(comparison, [decision])["review_required"])
        decision_without_justification = dict(decision, justification="")
        self.assertTrue(cp.review_gate(comparison, [decision_without_justification])["review_required"])

    def test_redirect_must_have_a_real_working_html_implementation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "new.html").write_text("<main>new</main>", encoding="utf-8")
            (root / "old.html").write_text(
                "<!doctype html><html><head>"
                "<meta http-equiv='refresh' content='0; url=new.html'>"
                "<link rel='canonical' href='https://mgifford.github.io/occ/new.html'>"
                "</head><body><a href='new.html'>new</a></body></html>",
                encoding="utf-8",
            )
            self.assertEqual(cp.validate_redirects(root, {"old.html": "new.html"}), [])
            # A JSON declaration without the public redirect document is not valid.
            (root / "old.html").unlink()
            self.assertTrue(cp.validate_redirects(root, {"old.html": "new.html"}))
            # An HTML stub without the public redirect mechanism is not valid.
            (root / "old.html").write_text("<html><body>moved</body></html>", encoding="utf-8")
            self.assertTrue(cp.validate_redirects(root, {"old.html": "new.html"}))


if __name__ == "__main__":
    unittest.main()
