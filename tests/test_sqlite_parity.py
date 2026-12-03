"""Tests proving SQLite curated tables match the curated CSV files."""

from pathlib import Path
import sqlite3
import sys
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from macroops.constants import EXPECTED_COLUMNS  # noqa: E402
from macroops.data.schema import read_csv_as_text  # noqa: E402
from macroops.paths import ProjectPaths  # noqa: E402


class TestSqliteParity(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.paths = ProjectPaths.from_config(ROOT)
        cls.csv_frames = {
            dataset: read_csv_as_text(cls.paths.curated_path(dataset))
            for dataset in EXPECTED_COLUMNS
        }
        uri = cls.paths.analytics_db.resolve().as_uri() + "?mode=ro"
        cls.connection = sqlite3.connect(uri, uri=True)
        cls.db_frames = {
            dataset: pd.read_sql_query(
                f'SELECT * FROM "{dataset}_curated"', cls.connection
            )
            for dataset in EXPECTED_COLUMNS
        }

    @classmethod
    def tearDownClass(cls) -> None:
        cls.connection.close()

    def _assert_table_matches_csv(self, dataset: str) -> None:
        csv_frame = self.csv_frames[dataset]
        db_frame = self.db_frames[dataset]

        self.assertEqual(list(csv_frame.columns), list(db_frame.columns))
        self.assertEqual(len(csv_frame), len(db_frame))

        for column in csv_frame.columns:
            with self.subTest(dataset=dataset, column=column):
                csv_values = csv_frame[column].astype(str).reset_index(drop=True)
                db_values = db_frame[column].reset_index(drop=True)
                numeric_db = pd.to_numeric(db_values, errors="coerce")

                is_serialized_bool = set(csv_values.unique()) <= {"True", "False"} and set(
                    numeric_db.dropna().unique()
                ) <= {0, 1}

                if is_serialized_bool:
                    expected = csv_values.map({"True": 1, "False": 0})
                    self.assertTrue(expected.eq(numeric_db.astype(int)).all())
                elif pd.api.types.is_numeric_dtype(db_values):
                    expected = pd.to_numeric(csv_values, errors="coerce").astype(float)
                    actual = numeric_db.astype(float)
                    self.assertTrue(
                        np.allclose(expected, actual, rtol=0, atol=1e-9)
                    )
                else:
                    self.assertTrue(csv_values.eq(db_values.astype(str)).all())

    def test_all_curated_tables_present(self) -> None:
        names = {
            row[0]
            for row in self.connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
        for dataset in EXPECTED_COLUMNS:
            self.assertIn(f"{dataset}_curated", names)
        self.assertIn("stage1_quality_summary", names)
        self.assertIn("stage1_lineage", names)

    def test_orders_sqlite_matches_csv(self) -> None:
        self._assert_table_matches_csv("orders")

    def test_inventory_sqlite_matches_csv(self) -> None:
        self._assert_table_matches_csv("inventory")

    def test_picking_sqlite_matches_csv(self) -> None:
        self._assert_table_matches_csv("picking")

    def test_delivery_sqlite_matches_csv(self) -> None:
        self._assert_table_matches_csv("delivery")

    def test_workforce_sqlite_matches_csv(self) -> None:
        self._assert_table_matches_csv("workforce")


if __name__ == "__main__":
    unittest.main()
