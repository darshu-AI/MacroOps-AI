"""Non-destructive Stage 1 curation.

Original source columns are copied unchanged. Derived typed columns and quality
flags are appended with explicit names. No value is corrected, imputed,
deduplicated, relabelled or removed.
"""

import json
import sqlite3
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from ..constants import (
    DATA_CLASSIFICATION,
    EXCEPTION_STATUS_VALUES,
    EXPECTED_COLUMNS,
    SNAPSHOT_TIMING_STATUS,
    WORKFORCE_CONFLICT_COLUMNS,
)
from .schema import parse_datetime_series


def _iso_datetime(series: pd.Series) -> pd.Series:
    return series.astype("string").fillna("")


def _numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="raise")


def _bool_counts(frame: pd.DataFrame, columns: list[str]) -> dict[str, Any]:
    return {
        column: {
            "true": int(frame[column].eq(True).sum()),
            "false": int(frame[column].eq(False).sum()),
        }
        for column in columns
    }


def _value_counts(frame: pd.DataFrame, column: str) -> dict[str, int]:
    counts = frame[column].value_counts(dropna=False)
    return {str(key): int(value) for key, value in counts.items()}


def _add_source_columns(frame: pd.DataFrame) -> pd.DataFrame:
    frame["source_row_number"] = np.arange(1, len(frame) + 1, dtype=np.int64)
    frame["data_classification"] = DATA_CLASSIFICATION
    return frame


def _add_snapshot_timing_columns(frame: pd.DataFrame) -> pd.DataFrame:
    frame["snapshot_timing_status"] = SNAPSHOT_TIMING_STATUS
    frame["snapshot_timestamp_present"] = False
    return frame


def _curate_orders(
    frame: pd.DataFrame,
    frames: dict[str, pd.DataFrame],
    coverage_sets: dict[str, set[str]],
) -> pd.DataFrame:
    result = frame.copy()
    order_time = parse_datetime_series(result["order_time"])
    promised_time = parse_datetime_series(result["promised_time"])
    actual_time = parse_datetime_series(result["actual_delivery_time"])

    result["order_time_parsed"] = _iso_datetime(order_time)
    result["promised_time_parsed"] = _iso_datetime(promised_time)
    result["actual_delivery_time_parsed"] = _iso_datetime(actual_time)
    result["timestamp_parse_ok"] = order_time.notna() & promised_time.notna() & actual_time.notna()

    timestamp_delay = (actual_time - promised_time).dt.total_seconds() / 60.0
    supplied_delay = _numeric(result["delivery_delay_minutes"])
    delay_difference = supplied_delay - timestamp_delay
    label = _numeric(result["sla_breached"]).astype(int)

    result["timestamp_delay_minutes"] = timestamp_delay.round(6)
    result["delay_minutes_difference"] = delay_difference.round(6)
    result["delay_magnitude_mismatch_gt_0_1min"] = delay_difference.abs().gt(0.1)
    result["sla_label_matches_timestamp_rule"] = (
        (actual_time > promised_time).astype(int).eq(label)
    )

    exception_mask = result["status"].isin(EXCEPTION_STATUS_VALUES)
    result["sla_status_cohort_provisional"] = np.where(
        exception_mask, "EXCEPTION_COHORT_UNRESOLVED", "DELIVERED_STATUS_COHORT_PROVISIONAL"
    )
    result["sla_rule_status"] = np.where(
        exception_mask,
        "SUPPLIED_LABEL_PRESERVED_SLA_RULE_UNRESOLVED",
        np.where(
            result["sla_label_matches_timestamp_rule"],
            "SUPPLIED_LABEL_PRESERVED_TIMESTAMP_RULE_MATCH",
            "SUPPLIED_LABEL_CONFLICTS_TIMESTAMP_RULE_REVIEW_REQUIRED",
        ),
    )
    result["sla_label_preserved"] = result["sla_breached"]

    picking_set = coverage_sets["picking"]
    delivery_set = coverage_sets["delivery"]

    def coverage_label(order_id: str) -> str:
        has_picking = order_id in picking_set
        has_delivery = order_id in delivery_set
        if has_picking and has_delivery:
            return "BOTH_PICKING_DELIVERY"
        if has_picking:
            return "PICKING_ONLY_UNEXPECTED"
        if has_delivery:
            return "DELIVERY_ONLY_UNEXPECTED"
        return "ORDER_ONLY"

    result["ops_record_coverage"] = result["order_id"].map(coverage_label)
    return _add_source_columns(result)


def _curate_inventory(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    system_stock = _numeric(result["system_stock"])
    physical_stock = _numeric(result["physical_stock"])
    supplied_variance = _numeric(result["stock_variance"])
    supplied_accuracy = _numeric(result["inventory_accuracy_pct"])

    expected_variance = physical_stock - system_stock
    expected_accuracy = np.minimum(physical_stock / system_stock, 1.0) * 100.0
    stockout_yes = result["stockout"].str.upper().eq("YES")
    physical_zero = physical_stock.eq(0)

    result["stock_variance_expected"] = expected_variance
    result["stock_variance_matches"] = supplied_variance.eq(expected_variance)
    result["inventory_accuracy_pct_expected"] = expected_accuracy.round(6)
    result["inventory_accuracy_abs_difference"] = (
        (supplied_accuracy - expected_accuracy).abs().round(6)
    )
    result["inventory_accuracy_matches_rounded_1dp"] = supplied_accuracy.round(1).eq(
        expected_accuracy.round(1)
    )
    result["stockout_flag_matches_physical_zero"] = stockout_yes.eq(physical_zero)
    result["negative_stock_variance_valid"] = supplied_variance.lt(0)
    return _add_source_columns(_add_snapshot_timing_columns(result))


def _curate_picking(
    frame: pd.DataFrame, frames: dict[str, pd.DataFrame], employee_ids: set[str]
) -> pd.DataFrame:
    result = frame.copy()
    pick_start = parse_datetime_series(result["pick_start"])
    pick_end = parse_datetime_series(result["pick_end"])
    result["pick_start_parsed"] = _iso_datetime(pick_start)
    result["pick_end_parsed"] = _iso_datetime(pick_end)
    result["timestamp_parse_ok"] = pick_start.notna() & pick_end.notna()

    order_time_by_id = parse_datetime_series(frames["orders"]["order_time"])
    order_time_by_id.index = frames["orders"]["order_id"]
    order_time = result["order_id"].map(order_time_by_id)

    item_count_by_id = frames["orders"].set_index("order_id")["item_count"]
    item_count = _numeric(result["order_id"].map(item_count_by_id))
    picked = _numeric(result["items_picked"])
    missing = _numeric(result["items_missing"])

    result["order_time_le_pick_start"] = order_time.le(pick_start)
    result["pick_start_le_pick_end"] = pick_start.le(pick_end)
    result["items_total_matches_order_count"] = picked.add(missing).eq(item_count)
    result["items_missing_present"] = missing.gt(0)

    direct_match = result["picker_id"].isin(employee_ids)
    result["picker_id_direct_workforce_match"] = direct_match
    result["picker_workforce_link_status"] = np.where(
        direct_match,
        "DIRECT_MATCH_REVIEW_REQUIRED",
        "NO_DIRECT_MATCH_CROSSWALK_REQUIRED",
    )
    return _add_source_columns(result)


def _curate_delivery(
    frame: pd.DataFrame, frames: dict[str, pd.DataFrame], employee_ids: set[str]
) -> pd.DataFrame:
    result = frame.copy()
    assignment = parse_datetime_series(result["assignment_time"])
    pickup = parse_datetime_series(result["pickup_time"])
    delivery_time = parse_datetime_series(result["delivery_time"])

    result["assignment_time_parsed"] = _iso_datetime(assignment)
    result["pickup_time_parsed"] = _iso_datetime(pickup)
    result["delivery_time_parsed"] = _iso_datetime(delivery_time)
    result["timestamp_parse_ok"] = assignment.notna() & pickup.notna() & delivery_time.notna()

    pick_end_by_id = parse_datetime_series(frames["picking"]["pick_end"])
    pick_end_by_id.index = frames["picking"]["order_id"]
    pick_end = result["order_id"].map(pick_end_by_id)

    actual_by_id = parse_datetime_series(frames["orders"]["actual_delivery_time"])
    actual_by_id.index = frames["orders"]["order_id"]
    order_actual = result["order_id"].map(actual_by_id)

    result["pick_end_le_assignment"] = pick_end.le(assignment)
    result["assignment_le_pickup"] = assignment.le(pickup)
    result["pickup_le_delivery_time"] = pickup.le(delivery_time)
    result["delivery_time_equals_order_actual"] = delivery_time.eq(order_actual)
    result["delivery_time_mismatch"] = delivery_time.ne(order_actual)
    result["delivery_time_authority_unresolved"] = True

    direct_match = result["rider_id"].isin(employee_ids)
    result["rider_id_direct_workforce_match"] = direct_match
    result["rider_workforce_link_status"] = np.where(
        direct_match,
        "DIRECT_MATCH_REVIEW_REQUIRED",
        "NO_DIRECT_MATCH_CROSSWALK_REQUIRED",
    )
    return _add_source_columns(result)


def _curate_workforce(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    counts = result["employee_id"].value_counts()
    occurrences = result["employee_id"].map(counts).astype(int)
    repeated = occurrences.gt(1)

    result["employee_id_occurrences"] = occurrences
    result["employee_id_repeated"] = repeated

    conflict_columns: list[str] = []
    for column in WORKFORCE_CONFLICT_COLUMNS:
        nunique = result.groupby("employee_id")[column].nunique(dropna=False)
        conflict_ids = set(nunique[nunique > 1].index)
        flag = f"employee_id_{column}_conflict"
        result[flag] = result["employee_id"].isin(conflict_ids)
        conflict_columns.append(flag)

    result["employee_id_any_attribute_conflict"] = result[conflict_columns].any(axis=1)
    result["workforce_identity_status"] = np.where(
        repeated, "UNRESOLVED_DUPLICATE_ID", "UNIQUE_IN_FILE"
    )
    result["picker_rider_link_status"] = "CROSSWALK_REQUIRED_NO_DIRECT_MATCH"
    return _add_source_columns(_add_snapshot_timing_columns(result))


def build_curated_frames(
    frames: dict[str, pd.DataFrame],
    coverage_sets: dict[str, set[str]] | None = None,
) -> dict[str, pd.DataFrame]:
    """Build curated copies with appended typed columns and quality flags."""
    coverage_sets = coverage_sets or {
        key: set(value) for key, value in frames.items() if "order_id" in value.columns
    }
    employee_ids = set(frames["workforce"]["employee_id"])

    return {
        "orders": _curate_orders(frames["orders"], frames, coverage_sets),
        "inventory": _curate_inventory(frames["inventory"]),
        "picking": _curate_picking(frames["picking"], frames, employee_ids),
        "delivery": _curate_delivery(frames["delivery"], frames, employee_ids),
        "workforce": _curate_workforce(frames["workforce"]),
    }


def build_curated_summary(
    curated: dict[str, pd.DataFrame], frames: dict[str, pd.DataFrame]
) -> dict[str, Any]:
    summary: dict[str, Any] = {
        "stage": "Stage 1 curated data summary",
        "data_classification": DATA_CLASSIFICATION,
        "datasets": {},
        "note": (
            "All metrics in this summary are structural validation counts from "
            "synthetic demonstration data. No business KPI was calculated."
        ),
    }

    for dataset, frame in curated.items():
        original_columns = EXPECTED_COLUMNS[dataset]
        added_columns = [column for column in frame.columns if column not in original_columns]
        summary["datasets"][dataset] = {
            "raw_rows": len(frames[dataset]),
            "curated_rows": len(frame),
            "original_columns_preserved": list(frame.columns[: len(original_columns)])
            == original_columns,
            "original_column_count": len(original_columns),
            "added_column_count": len(added_columns),
            "added_columns": added_columns,
            "raw_columns_unchanged": frame[original_columns].reset_index(drop=True).equals(
                frames[dataset][original_columns].reset_index(drop=True)
            ),
            "empty_cells": int(frame.eq("").sum().sum()),
            "quality_flags": _bool_counts(
                frame,
                [
                    column
                    for column in frame.columns
                    if frame[column].dtype == bool
                    and column != "data_classification"
                ],
            ),
        }

    summary["datasets"]["orders"]["provisional_status_cohorts"] = _value_counts(
        curated["orders"], "sla_status_cohort_provisional"
    )
    summary["datasets"]["orders"]["ops_record_coverage"] = _value_counts(
        curated["orders"], "ops_record_coverage"
    )
    summary["datasets"]["orders"]["sla_rule_status"] = _value_counts(
        curated["orders"], "sla_rule_status"
    )
    summary["datasets"]["workforce"]["workforce_identity_status"] = _value_counts(
        curated["workforce"], "workforce_identity_status"
    )
    return summary


def write_sqlite(
    curated: dict[str, pd.DataFrame],
    summary: dict[str, Any],
    transform_log: dict[str, Any],
    db_path: Path,
) -> None:
    """Write curated tables and Stage 1 evidence into a SQLite database."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as connection:
        for dataset, frame in curated.items():
            frame.to_sql(f"{dataset}_curated", connection, if_exists="replace", index=False)

        quality_rows = []
        for dataset, detail in summary["datasets"].items():
            for flag, counts in detail["quality_flags"].items():
                quality_rows.append(
                    {
                        "dataset": dataset,
                        "flag": flag,
                        "true_count": counts["true"],
                        "false_count": counts["false"],
                    }
                )
        pd.DataFrame(quality_rows).to_sql(
            "stage1_quality_summary", connection, if_exists="replace", index=False
        )

        lineage_rows = [
            {"key": key, "value": json.dumps(value, default=str, sort_keys=True)}
            for key, value in transform_log.items()
        ]
        pd.DataFrame(lineage_rows).to_sql(
            "stage1_lineage", connection, if_exists="replace", index=False
        )
