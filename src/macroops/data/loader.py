"""Read-only loader for Stage 1 curated data.

Prefers the existing SQLite analytical layer (reports/data/analytics.sqlite)
and falls back to the curated CSV files (Datasets/processed/). Raw files are
never read through this module; curated CSVs and the SQLite tables derived from
them are treated as read-only. No table is created, altered or deleted here
except the Stage 2 exception resolution log, which is written only through
macroops.exceptions.resolution_log.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import sqlite3

from ..paths import ProjectPaths
from .schema import read_csv_as_text

CURATED_TABLES = ("orders", "inventory", "picking", "delivery", "workforce")


def _sqlite_uri(db_path: Path) -> str:
    return db_path.resolve().as_uri() + "?mode=ro"


def load_curated_frame(paths: ProjectPaths, dataset: str) -> pd.DataFrame:
    """Load one curated dataset as a pandas DataFrame.

    SQLite is queried first through a read-only URI connection. If the analytics
    database is absent, the curated CSV is read as text (matching Stage 1
    read-only behaviour). All original columns arrive exactly as stored; typed
    and added columns are preserved.
    """
    db_path = paths.analytics_db
    if db_path.is_file():
        uri = _sqlite_uri(db_path)
        with sqlite3.connect(uri, uri=True) as connection:
            query = f'SELECT * FROM "{dataset}_curated"'
            return pd.read_sql_query(query, connection)
    csv_path = paths.curated_path(dataset)
    if not csv_path.is_file():
        raise FileNotFoundError(
            f"No curated source found for dataset {dataset!r}: "
            f"missing {db_path} and {csv_path}"
        )
    return read_csv_as_text(csv_path)


def load_curated_frames(paths: ProjectPaths | None = None) -> dict[str, pd.DataFrame]:
    """Load all five curated datasets keyed by dataset name."""
    paths = paths or ProjectPaths.from_config()
    return {dataset: load_curated_frame(paths, dataset) for dataset in CURATED_TABLES}


def load_stage1_summary(paths: ProjectPaths | None = None) -> dict[str, Any]:
    """Load the Stage 1 curated summary JSON (read-only evidence)."""
    import json

    paths = paths or ProjectPaths.from_config()
    path = paths.reports_stage1_dir / "curated_summary.json"
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)
