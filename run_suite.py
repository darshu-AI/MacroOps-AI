import unittest
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
suite = unittest.defaultTestLoader.discover(start_dir=str(ROOT / "tests"), pattern="test_*.py")
with (ROOT / "suite_results.txt").open("w", encoding="utf-8") as fh:
    runner = unittest.TextTestRunner(stream=fh, verbosity=2)
    result = runner.run(suite)
summary = {
    "tests_run": result.testsRun,
    "failures": len(result.failures),
    "errors": len(result.errors),
    "skipped": len(result.skipped),
    "successful": result.wasSuccessful(),
    "failure_list": [str(tb) for _, tb in result.failures],
    "error_list": [str(tb) for _, tb in result.errors],
}
with (ROOT / "suite_summary.json").open("w", encoding="utf-8") as fh:
    json.dump(summary, fh, indent=2)
print("DONE", summary["tests_run"], summary["failures"], summary["errors"])
raise SystemExit(0 if result.wasSuccessful() else 1)
