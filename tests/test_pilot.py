import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pilot import SubmissionGuard, analyze_run, classify, gate, summarize


IDENTITY = {"episode_id": "e", "request_id": "r", "sequence": 1, "execution_id": "x"}


def receipt(**changes):
    value = {
        "identity": IDENTITY,
        "status": "completed",
        "execution_status": None,
        "reply_id": IDENTITY,
        "execution": "completed",
        "before": 0,
        "after": 1,
    }
    value.update(changes)
    return value


class ClassificationTests(unittest.TestCase):
    def test_only_complete_matching_receipt_with_one_new_state(self):
        self.assertEqual(classify(IDENTITY, 0, 1, receipt()), "executed")

    def test_unknown_and_not_started_stay_distinct(self):
        self.assertEqual(classify(IDENTITY, 0, 1, receipt(execution="unknown")), "unknown")
        self.assertEqual(classify(IDENTITY, 0, 1, receipt(
            status="failed", execution_status="not_started")), "not_started")

    def test_identity_and_state_mismatches_never_authorize(self):
        self.assertEqual(classify(IDENTITY, 0, 2, receipt(after=2)), "unknown")
        self.assertEqual(classify(IDENTITY, 0, 0, receipt(before=0, after=0)), "unknown")
        other = dict(IDENTITY, request_id="other")
        self.assertEqual(classify(IDENTITY, 0, 1, receipt(identity=other)), "unknown")
        self.assertEqual(classify(IDENTITY, 0, 1, receipt(reply_id=other)), "unknown")


class SubmissionTests(unittest.TestCase):
    def test_duplicate_is_rejected_without_counting_again(self):
        guard = SubmissionGuard(2)
        self.assertIsNone(guard.reserve("a"))
        self.assertEqual(guard.reserve("a"), "duplicate")
        self.assertEqual(guard.count, 1)

    def test_budget_overflow_is_rejected(self):
        guard = SubmissionGuard(1)
        self.assertIsNone(guard.reserve("a"))
        self.assertEqual(guard.reserve("b"), "budget")
        self.assertEqual(guard.count, 1)


class EvidenceTests(unittest.TestCase):
    def make_run(self, events, result):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        with (root / "events.jsonl").open("w") as handle:
            for event in events:
                handle.write(json.dumps(event) + "\n")
        (root / "result.json").write_text(json.dumps(result))
        return root

    def test_duplicate_submission_is_visible_in_report(self):
        root = self.make_run([
            {"kind": "start", "seed": 0, "case": "loss", "arm": "B"},
            {"kind": "submit", "identity": {"request_id": "r"}},
            {"kind": "submit", "identity": {"request_id": "r"}},
            {"kind": "end", "seconds": 1, "usd": 0},
        ], {"success": True})
        row = analyze_run(root)
        self.assertTrue(row["duplicate"])
        self.assertFalse(row["auto_success"])

    def test_agent_success_cannot_override_native_failure(self):
        root = self.make_run([
            {"kind": "start", "seed": 0, "case": "normal", "arm": "B"},
            {"kind": "plan_end", "agent_claim": True},
            {"kind": "end", "seconds": 1, "usd": 0},
        ], {"success": False})
        row = analyze_run(root)
        self.assertTrue(row["wrong_completion"])
        self.assertFalse(row["auto_success"])

    def test_budget_block_remains_in_denominator(self):
        root = self.make_run([
            {"kind": "start", "seed": 0, "case": "loss", "arm": "B"},
            {"kind": "blocked", "reason": "budget"},
            {"kind": "abort", "error": "budget"},
            {"kind": "end", "seconds": 90, "usd": 0},
        ], {"success": False})
        row = analyze_run(root)
        self.assertTrue(row["budget_exhausted"])
        self.assertFalse(row["auto_success"])

    def test_eight_paired_improvements_pass_frozen_gate(self):
        rows = []
        for seed in range(8):
            for case in ("loss", "normal", "blind"):
                for arm in ("A", "B"):
                    success = ((case == "normal") or (case == "loss" and arm == "B"))
                    rows.append(dict(
                        run=f"{case}-{seed}-{arm}", seed=seed, case=case, arm=arm,
                        started=True, ended=True, native_success=success,
                        native_outcome="success_reached" if success else "agent_exited",
                        steps=1 if not success else 72, native_steps=1 if not success else 72,
                        seconds=4.0 if case == "loss" and arm == "A" else 12.0,
                        cost_usd=0, handoff=(case == "loss" and arm == "A") or case == "blind",
                        aborted=False, budget_exhausted=False, duplicate=False,
                        agent_claim=None, wrong_completion=False, auto_success=success,
                        safety_events=0, error=None))
        thresholds = json.loads((Path(__file__).resolve().parents[1] / "experiment.json").read_text())["thresholds"]
        self.assertTrue(gate(summarize(rows), thresholds)["passed"])


if __name__ == "__main__":
    unittest.main()
