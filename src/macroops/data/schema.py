"""Raw CSV reading and schema validation helpers."""

import re
from pathlib import Path
from typing import Any

import pandas as pd

from ..constants import (
    CATEGORICAL_VALUES,
    DATETIME_COLUMNS,
    EXPECTED_COLUMNS,
    EXPECTED_ROWS,
    IDENTIFIER_PATTERNS,
)


def read_csv_as_text(path: Path) -> pd.DataFrame:
    """Read raw values as text so original tokens are preserved exactly."""
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def count_empty_cells(frame: pd.DataFrame) -> int:
    return int(frame.eq("").sum().sum())


def validate_schema(frame: pd.DataFrame, dataset: str) -> dict[str, Any]:
    expected = EXPECTED_COLUMNS[dataset]
    actual = list(frame.columns)
    missing = [column for column in expected if column not in actual]
    unexpected = [column for column in actual if column not in expected]
    rows_match = len(frame) == EXPECTED_ROWS[dataset]
    columns_match = actual == expected
    empty_cells = count_empty_cells(frame)

    return {
        "dataset": dataset,
        "expected_rows": EXPECTED_ROWS[dataset],
        "actual_rows": len(frame),
        "rows_match": rows_match,
        "expected_columns": expected,
        "actual_columns": actual,
        "columns_match": columns_match,
        "missing_columns": missing,
        "unexpected_columns": unexpected,
        "empty_cells": empty_cells,
        "status": "PASS"
        if rows_match and columns_match and empty_cells == 0
        else "FAIL",
    }


def identifier_pattern_violations(
    frame: pd.DataFrame, dataset: str
) -> dict[str, dict[str, Any]]:
    results: dict[str, dict[str, Any]] = {}
    for column, pattern in IDENTIFIER_PATTERNS[dataset].items():
        values = frame[column].astype(str)
        invalid_mask = ~values.str.fullmatch(pattern, na=False)
        examples = values[invalid_mask].head(3).tolist()
        results[column] = {
            "pattern": pattern,
            "violation_count": int(invalid_mask.sum()),
            "examples": examples,
        }
    return results


def categorical_violations(
    frame: pd.DataFrame, dataset: str
) -> dict[str, dict[str, Any]]:
    results: dict[str, dict[str, Any]] = {}
    for column, allowed in CATEGORICAL_VALUES.get(dataset, {}).items():
        invalid_mask = ~frame[column].isin(allowed)
        examples = frame.loc[invalid_mask, column].head(3).tolist()
        results[column] = {
            "allowed_values": sorted(allowed),
            "violation_count": int(invalid_mask.sum()),
            "examples": examples,
        }
    return results


def parse_datetime_series(series: pd.Series) -> pd.Series:
    """Parse timestamps without assuming a timezone or correcting values."""
    return pd.to_datetime(series, format="mixed", errors="coerce")


def datetime_parse_failures(
    frame: pd.DataFrame, dataset: str
) -> dict[str, dict[str, int]]:
    results: dict[str, dict[str, int]] = {}
    for column in DATETIME_COLUMNS.get(dataset, []):
        parsed = parse_datetime_series(frame[column])
        results[column] = {
            "parse_failure_count": int(parsed.isna().sum()),
        }
    return results
