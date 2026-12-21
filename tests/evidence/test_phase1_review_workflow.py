"""Isolated fixtures for the Phase 1 review and baseline-promotion workflow."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import content_preservation as cp  # noqa: E402

CONTENT_DIR = ROOT / "docs" / "content-design"


class ReviewWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.comparison = {
            "baseline_id": "fixture-baseline",
            "observation_sha256": "a" * 64,
            "summary": {"requires_review": 1},
            "requires_review": [{
                "change": "modified",
                "category": "prose",
                "key": "fixture.html#section::p#0",
                "requires_review": True,
            }],
        }
        self.decision = {
            "id": "fixture-decision",
            "decision": "accepted",
            "baseline_id": self.comparison["baseline_id"],
            "approved_by": "Fixture reviewer",
            "approved_on": "2026-12-20",
            "justification": "An isolated review fixture, not a recorded approval.",
            "observation_sha256": self.comparison["observation_sha256"],
            "comparison_sha256": cp._sha256_object(self.comparison),
        }

    def test_pending_review_stays_unresolved(self):
        gate = cp.review_gate(self.comparison, [])
        self.assertTrue(gate["review_required"])
        self.assertEqual(gate["unreviewed"], self.comparison["requires_review"])
        self.assertFalse(cp.validate_no_unreviewed_changes(self.comparison, []))

    def test_valid_decision_clears_a_fixture_without_writing_live_decisions(self):
        decisions_path = CONTENT_DIR / "preservation-review-decisions.json"
        before = decisions_path.read_bytes()
        gate = cp.review_gate(self.comparison, [self.decision])
        self.assertFalse(gate["review_required"])
        self.assertEqual(gate["accepted_decisions"], ["fixture-decision"])
        self.assertTrue(cp.validate_no_unreviewed_changes(self.comparison, [self.decision]))
        # Loading the same valid decision from a file also clears the gate.
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "decisions.json"
            path.write_text(json.dumps({"decisions": [self.decision]}), encoding="utf-8")
            self.assertFalse(cp.review_gate(self.comparison, cp.load_decisions(path))["review_required"])
        # This test never manufactures a decision in the live file.
        self.assertEqual(decisions_path.read_bytes(), before)

    def test_invalid_and_stale_decisions_do_not_clear_the_fixture(self):
        invalid = {
            "changed observation": dict(self.decision, observation_sha256="0" * 64),
            "changed baseline": dict(self.decision, baseline_id="fixture-old-baseline"),
            "changed comparison": dict(self.decision, comparison_sha256="0" * 64),
            "missing justification": dict(self.decision, justification=""),
            "not accepted": dict(self.decision, decision="pending"),
        }
        for label, decision in invalid.items():
            with self.subTest(label=label):
                self.assertTrue(cp.review_gate(self.comparison, [decision])["review_required"])

    def test_current_comparison_is_approvable_by_a_bound_fixture_decision(self):
        comparison = json.loads((CONTENT_DIR / "preservation-comparison.json").read_text())
        decision = {
            "id": "fixture-current-decision",
            "decision": "accepted",
            "baseline_id": comparison["baseline_id"],
            "approved_by": "Fixture reviewer",
            "approved_on": "2026-12-20",
            "justification": "In-memory review fixture; no approval is written.",
            "observation_sha256": comparison["observation_sha256"],
            "comparison_sha256": cp._sha256_object(comparison),
        }
        self.assertFalse(cp.review_gate(comparison, [decision])["review_required"])

    def test_review_state_hashes_match_the_immutable_review_snapshot(self):
        state = json.loads(
            (CONTENT_DIR / "phase-1a-1b" / "review-state.json").read_text()
        )
        snapshot = json.loads((CONTENT_DIR / state["comparison_snapshot"]).read_text())
        self.assertEqual(state["baseline_id"], snapshot["baseline_id"])
        self.assertEqual(state["observation_sha256"], snapshot["observation_sha256"])
        self.assertEqual(state["comparison_sha256"], cp._sha256_object(snapshot))
        self.assertEqual(state["comparison_summary"], {
            key: snapshot["summary"][key]
            for key in ("added", "modified", "removed", "relocated", "requires_review")
        })

    def test_explicit_baseline_promotion_is_a_separate_validated_operation(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            baseline = copy.deepcopy(json.loads((CONTENT_DIR / "preservation-baseline.json").read_text()))
            observation = copy.deepcopy(json.loads((CONTENT_DIR / "preservation-observation.json").read_text()))
            cp.write_json(output / "preservation-baseline.json", baseline, compact=True)
            cp.write_json(output / "preservation-observation.json", observation, compact=True)
            approval = {
                "baseline_id": "fixture-approved-baseline-next",
                "previous_baseline_id": baseline["baseline_id"],
                "approved_by": "Fixture reviewer",
                "approved_on": "2026-12-20",
                "justification": "An isolated promotion fixture, not a recorded approval.",
                "observation_sha256": cp.observation_digest(observation),
            }
            approval_path = output / "approval.json"
            approval_path.write_text(json.dumps(approval), encoding="utf-8")
            original = (output / "preservation-baseline.json").read_bytes()
            approval["observation_sha256"] = "0" * 64
            approval_path.write_text(json.dumps(approval), encoding="utf-8")
            with self.assertRaises(ValueError):
                cp.approve_baseline(ROOT, approval_path, output)
            self.assertEqual((output / "preservation-baseline.json").read_bytes(), original)
            approval["observation_sha256"] = cp.observation_digest(observation)
            approval_path.write_text(json.dumps(approval), encoding="utf-8")
            promoted = cp.approve_baseline(ROOT, approval_path, output)
            self.assertEqual(promoted["baseline_id"], "fixture-approved-baseline-next")
            self.assertEqual(promoted["supersedes"], baseline["baseline_id"])
            self.assertEqual(cp.validate_base_identity(promoted), [])
            archived = output / "preservation-baselines" / f"{baseline['baseline_id']}.json"
            self.assertTrue(archived.exists())
            self.assertEqual(json.loads(archived.read_text())["baseline_id"], baseline["baseline_id"])


if __name__ == "__main__":
    unittest.main()
