"""Tests for direct relationship and contradiction verification."""

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from macroops.data.coverage import (  # noqa: E402
    contradiction_resolution,
    order_coverage_summary,
    workforce_identity_summary,
)
from macroops.data.relationships import validate_relationships  # noqa: E402
from macroops.data.preflight import run_preflight  # noqa: E402
from macroops.paths import ProjectPaths  # noqa: E402


class TestRelationships(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.paths = ProjectPaths.from_config(ROOT)
        _, cls.frames = run_preflight(cls.paths)
        cls.coverage = order_coverage_summary(cls.frames)
        cls.workforce = workforce_identity_summary(cls.frames)
        cls.relationships = validate_relationships(cls.frames)
        cls.contradictions = contradiction_resolution(cls.frames)

    def test_no_orphan_operational_rows(self) -> None:
        self.assertEqual(self.coverage["picking_orphans"], 0)
        self.assertEqual(self.coverage["delivery_orphans"], 0)

    def test_coverage_counts(self) -> None:
        self.assertEqual(self.coverage["total_orders"], 100_000)
        self.assertEqual(self.coverage["orders_with_both"], 25_000)
        self.assertEqual(self.coverage["orders_with_neither"], 75_000)
        self.assertTrue(self.coverage["picking_and_delivery_sets_identical"])

    def test_no_direct_resource_matches(self) -> None:
        checks = {item["check"]: item for item in self.relationships["checks"]}
        self.assertEqual(checks["picker_id direct employee_id matches"]["observed"], 0)
        self.assertEqual(checks["rider_id direct employee_id matches"]["observed"], 0)

    def test_workforce_duplicate_definitions(self) -> None:
        resolution = self.contradictions["checks"]["workforce_duplicate_counts"]
        self.assertEqual(resolution["duplicate_rows_above_first_occurrence"], 7_544)
        self.assertEqual(resolution["rows_involved_in_repeated_ids"], 9_831)
        self.assertEqual(self.workforce["full_row_duplicates"], 0)

    def test_delivery_time_mismatch_resolved(self) -> None:
        resolution = self.contradictions["checks"]["delivery_time_equality"]
        self.assertEqual(resolution["equality_count"], 0)
        self.assertEqual(resolution["mismatch_count"], 25_000)

    def test_delay_sign_resolved(self) -> None:
        resolution = self.contradictions["checks"]["delay_label_sign_vs_magnitude"]
        self.assertEqual(resolution["positive_delay_agreement_rows"], 99_734)
        self.assertEqual(resolution["breached_rows_with_zero_delay"], 266)
        self.assertEqual(resolution["not_breached_rows_with_positive_delay"], 0)

    def test_inventory_accuracy_rounding_resolved(self) -> None:
        resolution = self.contradictions["checks"]["inventory_accuracy_formula"]
        self.assertEqual(resolution["matches_when_rounded_to_1_decimal"], 40_000)
        self.assertLessEqual(resolution["max_abs_difference_before_rounding"], 0.05)


if __name__ == "__main__":
    unittest.main()
