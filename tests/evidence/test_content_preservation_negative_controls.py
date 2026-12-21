"""Negative controls for the Phase 0.1 preservation observation and gate.

Every mutation happens to an in-memory copy, or to a temporary directory. The
published site and canonical data are never modified by these tests.
"""
import copy
import json
import shutil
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

    def test_volatile_mcp_resource_refresh_does_not_fail_the_destination_gate(self):
        current = self.mutated()
        uri = next(
            uri for uri, path in current["mcp_resource_paths"].items()
            if path in cp.VOLATILE_JSON_FILES
        )
        current["mcp_resource_targets"][uri]["sha256"] = "0" * 64
        self.assertEqual(cp.mcp_destination_errors(self.baseline, current), [])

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
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            cp.write_json(output / "preservation-baseline.json", replaced, compact=True)
            with self.assertRaises(ValueError):
                cp.write_observation(ROOT, output)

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

    def test_baseline_promotion_requires_a_matching_explicit_approval(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            shutil.copyfile(BASELINE_PATH, output / "preservation-baseline.json")
            shutil.copyfile(
                ROOT / "docs" / "content-design" / "preservation-observation.json",
                output / "preservation-observation.json",
            )
            before = (output / "preservation-baseline.json").read_bytes()
            with self.assertRaises(ValueError):
                cp.approve_baseline(ROOT, None, output)
            self.assertEqual((output / "preservation-baseline.json").read_bytes(), before)
            approval = {
                "baseline_id": "fixture-approved-baseline-2",
                "previous_baseline_id": self.baseline["baseline_id"],
                "approved_by": "Fixture reviewer",
                "approved_on": "2026-12-20",
                "justification": "A reviewed fixture change.",
                "observation_sha256": "0" * 64,
            }
            approval_path = output / "approval.json"
            approval_path.write_text(json.dumps(approval), encoding="utf-8")
            with self.assertRaises(ValueError):
                cp.approve_baseline(ROOT, approval_path, output)
            self.assertEqual((output / "preservation-baseline.json").read_bytes(), before)
            observation = json.loads(
                (output / "preservation-observation.json").read_text(encoding="utf-8")
            )
            approval["observation_sha256"] = cp.observation_digest(observation)
            approval_path.write_text(json.dumps(approval), encoding="utf-8")
            new_baseline = cp.approve_baseline(ROOT, approval_path, output)
            self.assertEqual(new_baseline["baseline_id"], "fixture-approved-baseline-2")
            self.assertEqual(new_baseline["artifact"], "baseline")
            self.assertTrue(
                (output / "preservation-baselines" / f"{self.baseline['baseline_id']}.json").exists()
            )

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

    def test_exact_prose_moved_to_another_section_is_a_relocation(self):
        current = self.mutated()
        source = next(
            section for section in current["content_sections"]
            if section["key"] == "adoption.html#starting-points"
        )
        destination = next(
            section for section in current["content_sections"]
            if section["key"] == "adoption.html#data-first"
        )
        moved = source["blocks"].pop()
        destination["blocks"].append(moved)
        comparison = self.compare(current)
        self.assertTrue(any(
            item["change"] == "relocated" and item["category"] == "prose"
            and item.get("sha256") == moved["sha256"]
            for item in comparison["changes"]
        ))
        self.assertTrue(any(
            item["change"] == "relocated" and item["requires_review"]
            for item in comparison["changes"]
        ))

    def test_changed_licensing_evidence_is_detected(self):
        current = self.mutated()
        current["licensing"]["fhir-bridge"]["classification"] = "open-source"
        comparison = self.compare(current)
        self.assertTrue(any(
            item["change"] == "modified" and item["category"] == "licensing"
            and item["key"] == "fhir-bridge"
            for item in comparison["changes"]
        ))

    def test_changed_assessment_result_is_detected(self):
        current = self.mutated()
        current["assessment_results"]["starter-ehrbase-lhr"]["result"] = "partial"
        comparison = self.compare(current)
        self.assertTrue(any(
            item["change"] == "modified" and item["category"] == "assessment-result"
            and item["key"] == "starter-ehrbase-lhr"
            for item in comparison["changes"]
        ))

    def test_changed_or_removed_diagram_alternative_is_detected(self):
        current = self.mutated()
        image = current["image_alternatives"][0]
        image["alt"] = ""
        comparison = self.compare(current)
        self.assertTrue(any(
            item["change"] == "modified" and item["category"] == "image-alternative"
            and item["key"] == image["key"]
            for item in comparison["changes"]
        ))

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
            "baseline_id": self.baseline["baseline_id"],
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
