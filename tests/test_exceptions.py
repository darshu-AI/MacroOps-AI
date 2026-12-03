"""Tests for Stage 2 P0 Exception Management: detection and resolution log."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from macroops.data.loader import load_curated_frames  # noqa: E402
from macroops.exceptions.detector import (  # noqa: E402
    detect_exceptions,
    exception_summary,
)
from macroops.exceptions.rules import load_exception_rules  # noqa: E402
from macroops.exceptions.resolution_log import (  # noqa: E402
    init_resolution_log,
    list_exceptions,
    get_exception,
    resolution_statuses,
    update_status,
    upsert_exceptions,
)


class TestExceptionDetection(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.frames = load_curated_frames()
        cls.rules = load_exception_rules()
        cls.exceptions = detect_exceptions(cls.frames, cls.rules)
        cls.summary = exception_summary(cls.exceptions)

    def test_detected_exception_counts_match_verified_stage1_figures(self) -> None:
        by_rule = self.summary["by_rule"]
        self.assertEqual(by_rule["sla_breach"], 87_392)
        self.assertEqual(by_rule["exception_cohort_order"], 2_551)
        self.assertEqual(by_rule["stockout"], 3)
        self.assertEqual(by_rule["missing_items"], 2_920)
        self.assertEqual(by_rule["timeline_anomaly_pick_before_assign"], 24_006)
        self.assertEqual(by_rule["timeline_anomaly_delivery_time_authority"], 25_000)
        # Provisional threshold (B-09): inventory discrepancy > 10 units.
        self.assertEqual(by_rule["inventory_discrepancy"], 10_971)

    def test_exception_record_shape(self) -> None:
        for record in self.exceptions[:50]:
            for key in (
                "exception_id",
                "rule",
                "severity",
                "entity_type",
                "entity_id",
                "order_id",
                "store_id",
                "detail",
                "detected_at",
                "status",
            ):
                self.assertIn(key, record)
            self.assertEqual(record["status"], "OPEN")
            self.assertTrue(record["exception_id"].startswith("EXC-"))

    def test_historical_near_misses_match_the_delivered_snapshot(self) -> None:
        self.assertNotIn("sla_at_risk", self.summary["by_rule"])
        self.assertEqual(self.summary["by_rule"]["sla_near_miss"], 10_057)

    def test_near_miss_window_and_exclusions(self) -> None:
        # Boundary fixtures exercise the rule only; no records enter the dataset.
        frames = {name: frame.head(0).copy() for name, frame in self.frames.items()}
        orders = self.frames["orders"].head(7).copy()
        orders["status"] = ["Delivered_On_Time"] * 5 + ["Cancelled", "Failed"]
        orders["sla_breached"] = 0
        orders["promised_time"] = "2026-09-01 12:00:00"
        orders["actual_delivery_time"] = [
            "2026-09-01 11:00:00", "2026-09-01 12:00:00", "2026-09-01 10:59:59",
            "2026-09-01 12:00:01", None, "2026-09-01 11:59:00", "2026-09-01 11:59:00",
        ]
        frames["orders"] = orders
        rules = {"exception_rules": {"sla_near_miss": {"enabled": True, "max_minutes_until_promise": 60}}}
        found = detect_exceptions(frames, rules)
        self.assertCountEqual([e["order_id"] for e in found], orders["order_id"].iloc[:2])
        rules["exception_rules"]["sla_near_miss"]["max_minutes_until_promise"] = 1
        self.assertEqual([e["order_id"] for e in detect_exceptions(frames, rules)], [orders["order_id"].iloc[1]])

    def test_exception_ids_are_deterministic(self) -> None:
        second = detect_exceptions(self.frames, self.rules)
        self.assertEqual([r["exception_id"] for r in self.exceptions],
                         [r["exception_id"] for r in second])

    def test_severity_defaults(self) -> None:
        severities = {r["rule"]: r["severity"] for r in self.exceptions}
        stockout = [r for r in self.exceptions if r["rule"] == "stockout"][0]
        self.assertEqual(stockout["severity"], "critical")
        sla_breach = [r for r in self.exceptions if r["rule"] == "sla_breach"][0]
        self.assertEqual(sla_breach["severity"], "high")


class TestResolutionLog(unittest.TestCase):
    """Each test exercises the resolution log in an isolated SQLite database."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.frames = load_curated_frames()
        cls.exceptions = detect_exceptions(cls.frames, load_exception_rules())

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory(prefix="macroops_stage2_test_")
        self.addCleanup(directory.cleanup)
        self.db_copy = Path(directory.name) / "analytics.sqlite"
        init_resolution_log(self.db_copy)

    def test_upsert_inserts_all_exceptions_once(self) -> None:
        result = upsert_exceptions(self.db_copy, self.exceptions)
        self.assertEqual(result["inserted"], len(self.exceptions))
        self.assertEqual(result["already_present"], 0)
        rows = list_exceptions(self.db_copy)
        self.assertEqual(len(rows), len(self.exceptions))

    def test_upsert_is_idempotent(self) -> None:
        upsert_exceptions(self.db_copy, self.exceptions)
        result = upsert_exceptions(self.db_copy, self.exceptions)
        self.assertEqual(result["inserted"], 0)
        self.assertEqual(result["already_present"], len(self.exceptions))

    def test_existing_near_miss_keeps_resolution_history(self) -> None:
        record = next(e for e in self.exceptions if e["rule"] == "sla_near_miss")
        old_id = f"EXC-SLA_AT_RISK-ORDER-{record['order_id']}"
        upsert_exceptions(self.db_copy, [{**record, "exception_id": old_id, "rule": "sla_at_risk"}])
        # Seed a pre-migration resolution without invoking the new initializer.
        import sqlite3
        from contextlib import closing
        with closing(sqlite3.connect(self.db_copy)) as con, con:
            con.execute("UPDATE stage2_exception_resolution_log SET status='RESOLVED', "
                        "notes='Reviewed', resolved_at=updated_at WHERE exception_id=?", (old_id,))
            con.row_factory = sqlite3.Row
            before = dict(con.execute("SELECT * FROM stage2_exception_resolution_log").fetchone())
        self.assertEqual(upsert_exceptions(self.db_copy, [record])["inserted"], 0)
        self.assertEqual(get_exception(self.db_copy, old_id), {**before, "rule": "sla_near_miss"})

    def test_update_status_transitions(self) -> None:
        upsert_exceptions(self.db_copy, self.exceptions)
        exc_id = self.exceptions[0]["exception_id"]
        self.assertTrue(update_status(self.db_copy, exc_id, "RESOLVED", notes="Fixed"))
        upsert_exceptions(self.db_copy, self.exceptions[:1])
        self.assertEqual(resolution_statuses(self.db_copy)[exc_id], "RESOLVED")
        row = None
        for candidate in list_exceptions(self.db_copy):
            if candidate["exception_id"] == exc_id:
                row = candidate
                break
        self.assertIsNotNone(row)
        self.assertEqual(row["status"], "RESOLVED")
        self.assertEqual(row["notes"], "Fixed")
        self.assertIsNotNone(row["resolved_at"])

    def test_update_status_rejects_invalid_status(self) -> None:
        upsert_exceptions(self.db_copy, self.exceptions)
        exc_id = self.exceptions[0]["exception_id"]
        with self.assertRaises(ValueError):
            update_status(self.db_copy, exc_id, "NOT_A_STATUS")

    def test_list_exceptions_ordered_by_severity(self) -> None:
        upsert_exceptions(self.db_copy, self.exceptions)
        rows = list_exceptions(self.db_copy)
        ranks = {"critical": 5, "high": 4, "medium": 3, "low": 2, "info": 1}
        observed = [ranks[row["severity"]] for row in rows]
        self.assertEqual(observed, sorted(observed, reverse=True))
