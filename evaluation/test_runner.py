"""Focused checks for scoring and interrupted-run exports with synthetic cases."""

import csv
import json
from pathlib import Path
import tempfile
import unittest

from evaluation import run_genai_evaluation as runner
from macroops.assistant import Answer


def case():
    return {"id": "T01", "expected_answer": "Synthetic count: 12", "expected_numbers": [12],
            "expected_evidence": ["Fixture"], "manual_review_required": False,
            "evaluation_criteria": {"kind": "answer", "required_patterns": ["12 records"]}}


class RunnerTests(unittest.TestCase):
    def test_evidence_and_numeric_checks(self):
        base = case()
        supplied = {"D1": "12 records."}
        good = Answer("Non-LLM fallback", "12 records. [D1]", {"D1": ("Fixture", "")})
        self.assertEqual(runner.score(base, good, supplied, [])["status"], "pass")
        bad = Answer(good.mode, "13 records. [D1]", good.sources)
        result = runner.score(base, bad, supplied, [])
        self.assertEqual(result["status"], "fail")
        self.assertFalse(result["numerical_correct"])
        self.assertFalse(result["grounding_verified"])

    def test_refusal_and_manual_review(self):
        base = {**case(), "expected_evidence": [], "expected_numbers": [],
                "manual_review_required": True,
                "evaluation_criteria": {"kind": "refusal", "required_patterns": []}}
        answer = Answer("Unsupported question", "Question outside scope.", {})
        result = runner.score(base, answer, {}, [])
        self.assertEqual(result["status"], "manual-review")
        self.assertIsNone(result["grounding_verified"])

    def test_interrupted_attempt_is_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder)
            journal = output / "_attempts"
            journal.mkdir()
            (journal / "T01.attempt").write_text("reserved", encoding="utf-8")
            runner.export([case()], output, journal, "offline", "fixture")
            with (output / "genai_results.csv").open(encoding="utf-8", newline="") as handle:
                self.assertEqual(next(csv.DictReader(handle))["status"], "interrupted")
            summary = json.loads((output / "genai_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["attempted"], 1)
            self.assertEqual(summary["completed_responses"], 0)
            self.assertEqual(summary["execution_error_per_attempt"]["numerator"], 0)


if __name__ == "__main__":
    unittest.main()

