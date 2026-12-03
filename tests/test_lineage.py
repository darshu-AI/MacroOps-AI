"""Tests for Stage 1 lineage and raw-file preservation."""

from pathlib import Path
import hashlib
import json
import sqlite3
from contextlib import closing
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from macroops.constants import DATA_CLASSIFICATION  # noqa: E402
from macroops.data.preflight import verify_checksums  # noqa: E402
from macroops.paths import ProjectPaths  # noqa: E402


class TestLineage(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.paths = ProjectPaths.from_config(ROOT)
        cls.transform_log = json.loads(
            (cls.paths.reports_stage1_dir / "transform_log.json").read_text(
                encoding="utf-8"
            )
        )

    def test_transform_log_status(self) -> None:
        self.assertEqual(self.transform_log["status"], "PASS")
        self.assertEqual(
            self.transform_log["data_classification"], DATA_CLASSIFICATION
        )

    def test_raw_checksums_still_match_after_build(self) -> None:
        result = verify_checksums(self.paths.raw_dir, self.paths.manifest_path)
        self.assertTrue(result["all_match"])

    def test_post_build_checksums_recorded(self) -> None:
        self.assertTrue(
            self.transform_log["post_build_checksum_verification"]["all_match"]
        )

    def test_curated_output_hashes_match_files(self) -> None:
        for name, detail in self.transform_log["outputs"]["curated_csv"].items():
            with self.subTest(name=name):
                path = self.paths.root / detail["path"]
                digest = hashlib.sha256(path.read_bytes()).hexdigest()
                self.assertEqual(digest, detail["sha256"])

    def test_unresolved_rules_are_recorded(self) -> None:
        text = " ".join(self.transform_log["unresolved_business_rules"])
        self.assertIn("Cancelled", text)
        self.assertIn("Failed", text)
        self.assertIn("workforce", text.lower())

    def test_report_paths_are_portable(self) -> None:
        reports = self.paths.reports_stage1_dir
        preflight = json.loads((reports / "raw_preflight.json").read_text(encoding="utf-8"))
        validation = json.loads((reports / "curated_validation.json").read_text(encoding="utf-8"))
        source, outputs = self.transform_log["source"], self.transform_log["outputs"]
        for report in (source, preflight):
            self.assertEqual(report["raw_dir"], self.paths.report_path(self.paths.raw_dir))
            self.assertEqual(report["manifest_path"], self.paths.report_path(self.paths.manifest_path))
        self.assertEqual(outputs["reports_dir"], self.paths.report_path(reports))
        self.assertEqual(outputs["analytics_db"], self.paths.report_path(self.paths.analytics_db))
        self.assertEqual(validation["analytics_db"]["path"], outputs["analytics_db"])
        for name, data in validation["datasets"].items():
            expected = self.paths.curated_path(name).relative_to(ROOT).as_posix()
            self.assertEqual(data["path"], expected)
            self.assertEqual(outputs["curated_csv"][Path(expected).name]["path"], expected)

    def test_sqlite_lineage_matches_saved_report(self) -> None:
        uri = self.paths.analytics_db.as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as con:
            stored = {k: json.loads(v) for k, v in con.execute("SELECT key, value FROM stage1_lineage")}
        self.assertEqual(stored, self.transform_log)

    def test_b10_recorded_as_deferred(self) -> None:
        text = " ".join(self.transform_log["unresolved_business_rules"])
        self.assertIn("B-10", text)
        self.assertIn("DEFERRED_OUT_OF_STAGE1_SCOPE", text)

    def test_snapshot_timing_rule_recorded(self) -> None:
        rule_ids = " ".join(rule["id"] for rule in self.transform_log["rules_applied"])
        self.assertIn("C-19", rule_ids)


if __name__ == "__main__":
    unittest.main()
