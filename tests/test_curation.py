"""Tests for non-destructive Stage 1 curated outputs."""

from pathlib import Path
import json
import sys
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from macroops.constants import (  # noqa: E402
    DATA_CLASSIFICATION,
    EXCEPTION_STATUS_VALUES,
    EXPECTED_COLUMNS,
    EXPECTED_ROWS,
    SNAPSHOT_TIMING_STATUS,
)
from macroops.data.schema import parse_datetime_series, read_csv_as_text  # noqa: E402
from macroops.paths import ProjectPaths  # noqa: E402


class TestCuration(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.paths = ProjectPaths.from_config(ROOT)
        cls.summary = json.loads(
            (cls.paths.reports_stage1_dir / "curated_summary.json").read_text(
                encoding="utf-8"
            )
        )
        cls.raw = {
            dataset: read_csv_as_text(cls.paths.raw_path(dataset))
            for dataset in EXPECTED_COLUMNS
        }
        cls.curated = {
            dataset: read_csv_as_text(cls.paths.curated_path(dataset))
            for dataset in EXPECTED_COLUMNS
        }

    def test_curated_row_counts_equal_raw(self) -> None:
        for dataset, expected in EXPECTED_ROWS.items():
            with self.subTest(dataset=dataset):
                self.assertEqual(len(self.curated[dataset]), expected)

    def test_original_columns_and_values_unchanged(self) -> None:
        for dataset, expected_columns in EXPECTED_COLUMNS.items():
            with self.subTest(dataset=dataset):
                curated = self.curated[dataset]
                raw = self.raw[dataset]
                self.assertEqual(
                    list(curated.columns[: len(expected_columns)]), expected_columns
                )
                self.assertEqual(len(curated), len(raw))
                self.assertTrue(
                    curated[expected_columns]
                    .reset_index(drop=True)
                    .equals(raw[expected_columns].reset_index(drop=True))
                )

    def test_sla_rule_status_derived_from_timestamp_match_flag(self) -> None:
        orders_raw = self.raw["orders"]
        orders_curated = self.curated["orders"]
        promised = parse_datetime_series(orders_raw["promised_time"])
        actual = parse_datetime_series(orders_raw["actual_delivery_time"])
        label = pd.to_numeric(orders_raw["sla_breached"]).astype(int)
        timestamp_match = (actual > promised).astype(int).eq(label)
        exception_mask = orders_raw["status"].isin(EXCEPTION_STATUS_VALUES)

        expected = np.where(
            exception_mask,
            "SUPPLIED_LABEL_PRESERVED_SLA_RULE_UNRESOLVED",
            np.where(
                timestamp_match,
                "SUPPLIED_LABEL_PRESERVED_TIMESTAMP_RULE_MATCH",
                "SUPPLIED_LABEL_CONFLICTS_TIMESTAMP_RULE_REVIEW_REQUIRED",
            ),
        )
        self.assertTrue(orders_curated["sla_rule_status"].eq(expected).all())
        self.assertEqual(int(exception_mask.sum()), 2_551)
        self.assertEqual(
            int(
                orders_curated["sla_rule_status"]
                .eq("SUPPLIED_LABEL_CONFLICTS_TIMESTAMP_RULE_REVIEW_REQUIRED")
                .sum()
            ),
            0,
        )

    def test_snapshot_timing_unknown_flags(self) -> None:
        for dataset in ("inventory", "workforce"):
            with self.subTest(dataset=dataset):
                curated = self.curated[dataset]
                self.assertTrue(
                    curated["snapshot_timing_status"]
                    .eq(SNAPSHOT_TIMING_STATUS)
                    .all()
                )
                self.assertTrue(
                    curated["snapshot_timestamp_present"].eq("False").all()
                )

    def test_synthetic_classification_on_every_row(self) -> None:
        for dataset, curated in self.curated.items():
            with self.subTest(dataset=dataset):
                self.assertTrue(
                    curated["data_classification"].eq(DATA_CLASSIFICATION).all()
                )

    def test_supplied_sla_label_preserved(self) -> None:
        orders = self.curated["orders"]
        self.assertTrue(orders["sla_breached"].equals(orders["sla_label_preserved"]))

    def test_workforce_not_deduplicated(self) -> None:
        workforce = self.curated["workforce"]
        self.assertEqual(len(workforce), EXPECTED_ROWS["workforce"])
        self.assertTrue(workforce["employee_id_repeated"].eq("True").any())

    def test_summary_records_added_columns(self) -> None:
        for dataset, curated in self.curated.items():
            with self.subTest(dataset=dataset):
                detail = self.summary["datasets"][dataset]
                self.assertTrue(detail["original_columns_preserved"])
                self.assertTrue(detail["raw_columns_unchanged"])
                self.assertGreater(detail["added_column_count"], 0)


if __name__ == "__main__":
    unittest.main()
