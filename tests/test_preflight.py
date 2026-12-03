"""Tests for read-only raw preflight checks."""

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from macroops.constants import EXPECTED_ROWS  # noqa: E402
from macroops.data.preflight import run_preflight  # noqa: E402
from macroops.paths import ProjectPaths  # noqa: E402


class TestPreflight(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.paths = ProjectPaths.from_config(ROOT)
        cls.report, cls.frames = run_preflight(cls.paths)

    def test_overall_status_pass(self) -> None:
        self.assertEqual(self.report["status"], "PASS")

    def test_checksums_match_manifest(self) -> None:
        self.assertTrue(self.report["checksums"]["all_match"])
        self.assertEqual(self.report["checksums"]["missing_files"], [])
        self.assertEqual(self.report["checksums"]["unexpected_files"], [])

    def test_expected_row_counts(self) -> None:
        for dataset, expected in EXPECTED_ROWS.items():
            with self.subTest(dataset=dataset):
                self.assertEqual(len(self.frames[dataset]), expected)

    def test_no_null_cells_or_parse_failures(self) -> None:
        self.assertEqual(self.report["summary"]["total_empty_cells"], 0)
        self.assertEqual(self.report["summary"]["total_datetime_parse_failures"], 0)

    def test_no_identifier_violations(self) -> None:
        self.assertEqual(self.report["summary"]["total_identifier_violations"], 0)


if __name__ == "__main__":
    unittest.main()
