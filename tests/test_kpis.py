"""Tests for Stage 2 P0 KPI calculations (dashboard source of truth).

Expected values are computed directly from the curated Stage 1 data, which is
static synthetic demonstration data. Unresolved business rules (B-01 to B-04)
are honoured: Cancelled/Failed orders are the exception cohort and are
excluded from the SLA denominator.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from macroops.data.loader import load_curated_frames  # noqa: E402
from macroops.kpi.calculator import (  # noqa: E402
    dashboard_kpis,
    delivery_performance_kpis,
    inventory_kpis,
    order_volume_kpis,
    picking_kpis,
)


class TestKpis(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.frames = load_curated_frames()
        cls.kpis = dashboard_kpis(cls.frames)

    def test_order_volume_verified_counts(self) -> None:
        volume = self.kpis["order_volume"]
        self.assertEqual(volume["total_orders"], 100_000)
        self.assertEqual(volume["delivered_cohort_size"], 97_449)
        self.assertEqual(volume["exception_cohort_size"], 2_551)
        self.assertEqual(volume["orders_by_status"]["Delivered_Late"], 87_392)
        self.assertEqual(volume["orders_by_status"]["Delivered_On_Time"], 10_057)
        self.assertEqual(volume["orders_by_status"]["Cancelled"], 1_795)
        self.assertEqual(volume["orders_by_status"]["Failed"], 756)
        self.assertEqual(volume["orders_with_both_picking_and_delivery"], 25_000)
        self.assertEqual(volume["orders_order_only"], 75_000)

    def test_exception_cohort_excluded_from_sla_denominator(self) -> None:
        volume = self.kpis["order_volume"]
        self.assertEqual(
            volume["delivered_cohort_size"] + volume["exception_cohort_size"],
            volume["total_orders"],
        )
        perf = self.kpis["delivery_performance"]
        self.assertEqual(perf["delivered_cohort_size"], volume["delivered_cohort_size"])
        self.assertEqual(
            perf["sla_breached_count"] + perf["sla_not_breached_count"],
            perf["delivered_cohort_size"],
        )

    def test_sla_breach_rate_is_cohort_aware(self) -> None:
        perf = self.kpis["delivery_performance"]
        self.assertAlmostEqual(perf["sla_breach_rate"], 87_392 / 97_449, places=6)
        self.assertAlmostEqual(perf["sla_on_time_rate"], 10_057 / 97_449, places=6)
        self.assertEqual(perf["sla_label_matches_timestamp_rule_count"], 97_449)

    def test_delivery_delay_bounds(self) -> None:
        perf = self.kpis["delivery_performance"]
        self.assertLess(perf["min_timestamp_delay_minutes"], 0)  # early deliveries exist
        self.assertGreater(perf["avg_timestamp_delay_minutes"], 0)
        self.assertLessEqual(perf["max_timestamp_delay_minutes"], 40)

    def test_picking_kpis(self) -> None:
        pick = self.kpis["picking"]
        self.assertEqual(pick["picking_records"], 25_000)
        self.assertEqual(pick["orders_with_missing_items"], 2_920)
        self.assertEqual(pick["total_items_missing"], 3_100)
        self.assertTrue(pick["item_reconciliation_all_orders"])

    def test_inventory_kpis(self) -> None:
        inv = self.kpis["inventory"]
        self.assertEqual(inv["inventory_rows"], 40_000)
        self.assertEqual(inv["distinct_stores"], 100)
        self.assertEqual(inv["distinct_skus"], 500)
        self.assertEqual(inv["stockout_rows"], 3)
        self.assertEqual(inv["discrepancy_threshold_units"], 10.0)
        self.assertGreater(inv["discrepancy_rows"], 0)

    def test_inventory_threshold_parameter(self) -> None:
        strict = inventory_kpis(self.frames["inventory"], discrepancy_threshold_units=1.0)
        loose = inventory_kpis(self.frames["inventory"], discrepancy_threshold_units=100.0)
        self.assertGreaterEqual(strict["discrepancy_rows"], loose["discrepancy_rows"])

    def test_operational_timeline_preserved_flags(self) -> None:
        tl = self.kpis["operational_timeline"]
        self.assertEqual(tl["joined_operational_rows"], 25_000)
        self.assertEqual(tl["pick_end_after_assignments"], 24_006)
        self.assertEqual(tl["delivery_time_equals_order_actual"], 0)
        self.assertEqual(tl["delivery_time_mismatch"], 25_000)


if __name__ == "__main__":
    unittest.main()
