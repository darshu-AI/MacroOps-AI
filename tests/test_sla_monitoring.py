"""Tests for Stage 2 P0 Order SLA Monitoring."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from macroops.data.loader import load_curated_frames  # noqa: E402
from macroops.sla.monitor import (  # noqa: E402
    filter_sla_orders,
    sla_orders,
    sla_summary,
)


class TestSLAMonitoring(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.frames = load_curated_frames()
        cls.orders = cls.frames["orders"]
        cls.summary = sla_summary(cls.orders)
        cls.sla_frame = sla_orders(cls.orders)

    def test_summary_cohort_denominator(self) -> None:
        # Breach-rate denominator excludes Cancelled/Failed (exception cohort).
        self.assertEqual(self.summary["delivered_cohort_size"], 97_449)
        self.assertEqual(self.summary["exception_cohort_size"], 2_551)
        self.assertEqual(self.summary["sla_breached_count"], 87_392)
        self.assertAlmostEqual(self.summary["sla_breach_rate"], 87_392 / 97_449, places=6)

    def test_sla_frame_has_cohort_column(self) -> None:
        self.assertIn("sla_cohort", self.sla_frame.columns)
        cohorts = self.sla_frame["sla_cohort"].value_counts()
        self.assertEqual(cohorts["DELIVERED_STATUS_COHORT_PROVISIONAL"], 97_449)
        self.assertEqual(cohorts["EXCEPTION_COHORT_UNRESOLVED"], 2_551)

    def test_breach_rate_by_status(self) -> None:
        by_status = self.summary["breach_rate_by_status"]
        self.assertEqual(by_status["Delivered_Late"]["total"], 87_392)
        self.assertEqual(by_status["Delivered_Late"]["breached"], 87_392)
        self.assertEqual(by_status["Delivered_Late"]["breach_rate"], 1.0)
        self.assertEqual(by_status["Delivered_On_Time"]["breached"], 0)
        self.assertEqual(by_status["Delivered_On_Time"]["breach_rate"], 0.0)
        # Exception statuses appear for visibility but are excluded from the rate.
        self.assertEqual(by_status["Cancelled"]["total"], 1_795)
        self.assertEqual(by_status["Failed"]["total"], 756)
        self.assertIsNone(by_status["Cancelled"]["breach_rate"])
        self.assertIsNone(by_status["Failed"]["breach_rate"])

    def test_single_day_filter_includes_entire_day(self) -> None:
        date = self.orders["order_time"].iloc[0][:10]
        expected = self.orders.loc[self.orders["order_time"].str.startswith(date), "order_id"]
        filtered = filter_sla_orders(self.orders, from_order_time=date, to_order_time=date)
        self.assertEqual(filtered["order_id"].tolist(), expected.tolist())

    def test_filters_reduce_rows(self) -> None:
        filtered = filter_sla_orders(
            self.orders,
            stores=["ST009"],
            statuses=["Delivered_Late"],
            cohorts=None,
            breached_only=True,
            from_order_time="2026-09-01",
            to_order_time="2026-09-30",
        )
        self.assertGreater(len(filtered), 0)
        for _, row in filtered.iterrows():
            self.assertEqual(row["store_id"], "ST009")
            self.assertEqual(row["status"], "Delivered_Late")

    def test_cohort_filter(self) -> None:
        delivered_only = filter_sla_orders(
            self.orders, cohorts=["DELIVERED_STATUS_COHORT_PROVISIONAL"]
        )
        self.assertEqual(len(delivered_only), 97_449)
        exception_only = filter_sla_orders(
            self.orders, cohorts=["EXCEPTION_COHORT_UNRESOLVED"]
        )
        self.assertEqual(len(exception_only), 2_551)

    def test_supplied_label_preserved(self) -> None:
        frame = self.sla_frame
        import pandas as pd

        label = pd.to_numeric(frame["sla_breached"], errors="coerce")
        self.assertTrue(label.isin([0, 1]).all())
        self.assertEqual(int(label.sum()), 89_674)
