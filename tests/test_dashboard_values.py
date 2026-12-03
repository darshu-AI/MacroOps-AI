"""Tests that dashboard KPI values reconcile between pandas and SQLite.

This is the Definition of Done check: every headline KPI is calculated twice
(in pandas over curated frames, and in SQL over the read-only SQLite
analytical layer) and the two independent calculations must agree.
"""

from __future__ import annotations

import sqlite3
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from macroops.data.loader import load_curated_frames  # noqa: E402
from macroops.paths import ProjectPaths  # noqa: E402
from macroops.kpi.reconcile import reconcile_pandas_vs_sqlite  # noqa: E402


class TestDashboardReconciliation(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.frames = load_curated_frames()
        db_path = ProjectPaths.from_config(ROOT).analytics_db
        uri = db_path.resolve().as_uri() + "?mode=ro"
        cls.connection = sqlite3.connect(uri, uri=True)
        cls.reconciliation = reconcile_pandas_vs_sqlite(cls.frames, cls.connection)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.connection.close()

    def test_all_kpis_reconcile(self) -> None:
        self.assertTrue(self.reconciliation["reconciled"])
        for group, detail in self.reconciliation["checks"].items():
            with self.subTest(group=group):
                self.assertTrue(detail["all_pass"], msg=f"{group}: {detail}")

    def test_reconciliation_covers_all_headline_groups(self) -> None:
        expected = {
            "order_volume",
            "delivery_performance",
            "picking",
            "inventory",
            "operational_timeline",
        }
        self.assertEqual(set(self.reconciliation["checks"].keys()), expected)
