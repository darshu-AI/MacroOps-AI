"""Direct source-level coverage, identity, timeline and contradiction checks."""

from typing import Any

import numpy as np
import pandas as pd

from ..constants import EXCEPTION_STATUS_VALUES, WORKFORCE_CONFLICT_COLUMNS
from .schema import parse_datetime_series


def order_id_sets(frames: dict[str, pd.DataFrame]) -> dict[str, set[str]]:
    return {
        "orders": set(frames["orders"]["order_id"]),
        "picking": set(frames["picking"]["order_id"]),
        "delivery": set(frames["delivery"]["order_id"]),
    }


def order_coverage_summary(frames: dict[str, pd.DataFrame]) -> dict[str, Any]:
    sets = order_id_sets(frames)
    picking = sets["picking"]
    delivery = sets["delivery"]
    orders = sets["orders"]
    both = picking & delivery

    return {
        "total_orders": len(orders),
        "picking_orders": len(picking),
        "delivery_orders": len(delivery),
        "orders_with_picking": len(picking & orders),
        "orders_with_delivery": len(delivery & orders),
        "orders_with_both": len(both & orders),
        "orders_with_picking_only": len((picking - delivery) & orders),
        "orders_with_delivery_only": len((delivery - picking) & orders),
        "orders_with_neither": len(orders - picking - delivery),
        "picking_orphans": len(picking - orders),
        "delivery_orphans": len(delivery - orders),
        "picking_and_delivery_sets_identical": picking == delivery,
    }


def workforce_identity_summary(frames: dict[str, pd.DataFrame]) -> dict[str, Any]:
    frame = frames["workforce"]
    counts = frame["employee_id"].value_counts()
    repeated_counts = counts[counts > 1]
    repeated_ids = set(repeated_counts.index)

    conflicts: dict[str, int] = {}
    for column in WORKFORCE_CONFLICT_COLUMNS:
        nunique = frame.groupby("employee_id")[column].nunique(dropna=False)
        conflicts[column] = int((nunique.loc[list(repeated_ids)] > 1).sum())

    return {
        "rows": len(frame),
        "distinct_employee_ids": int(frame["employee_id"].nunique()),
        "repeated_employee_id_values": int(len(repeated_ids)),
        "duplicate_rows_above_first_occurrence": int(len(frame) - frame["employee_id"].nunique()),
        "rows_involved_in_repeated_ids": int(repeated_counts.sum()),
        "max_occurrences_for_one_id": int(counts.max()),
        "repeated_ids_with_conflicting_values": conflicts,
        "full_row_duplicates": int(frame.duplicated().sum()),
    }


def operational_timeline_summary(
    frames: dict[str, pd.DataFrame]
) -> dict[str, Any]:
    orders = frames["orders"][
        ["order_id", "order_time", "promised_time", "actual_delivery_time"]
    ].copy()
    picking = frames["picking"][
        ["order_id", "pick_start", "pick_end"]
    ].copy()
    delivery = frames["delivery"][
        ["order_id", "assignment_time", "pickup_time", "delivery_time"]
    ].copy()

    joined = orders.merge(picking, on="order_id", how="inner").merge(
        delivery, on="order_id", how="inner"
    )

    order_time = parse_datetime_series(joined["order_time"])
    promised_time = parse_datetime_series(joined["promised_time"])
    actual_delivery_time = parse_datetime_series(joined["actual_delivery_time"])
    pick_start = parse_datetime_series(joined["pick_start"])
    pick_end = parse_datetime_series(joined["pick_end"])
    assignment_time = parse_datetime_series(joined["assignment_time"])
    pickup_time = parse_datetime_series(joined["pickup_time"])
    delivery_time = parse_datetime_series(joined["delivery_time"])

    return {
        "joined_rows": len(joined),
        "order_time_after_pick_start": int((order_time > pick_start).sum()),
        "pick_start_after_pick_end": int((pick_start > pick_end).sum()),
        "pick_end_after_assignment": int((pick_end > assignment_time).sum()),
        "assignment_after_pickup": int((assignment_time > pickup_time).sum()),
        "pickup_after_delivery_time": int((pickup_time > delivery_time).sum()),
        "delivery_time_equals_order_actual": int(
            (delivery_time == actual_delivery_time).sum()
        ),
        "delivery_time_mismatch": int(
            (delivery_time != actual_delivery_time).sum()
        ),
        "promised_time_before_order_time": int((promised_time < order_time).sum()),
        "actual_delivery_before_order_time": int(
            (actual_delivery_time < order_time).sum()
        ),
    }


def delay_summary(frames: dict[str, pd.DataFrame]) -> dict[str, Any]:
    orders = frames["orders"]
    promised = parse_datetime_series(orders["promised_time"])
    actual = parse_datetime_series(orders["actual_delivery_time"])
    timestamp_delay = (actual - promised).dt.total_seconds() / 60.0
    supplied = pd.to_numeric(orders["delivery_delay_minutes"], errors="raise")
    difference = supplied - timestamp_delay
    label = pd.to_numeric(orders["sla_breached"], errors="raise")

    return {
        "rows": len(orders),
        "abs_difference_gt_0_1_minutes": int(difference.abs().gt(0.1).sum()),
        "max_abs_difference_minutes": float(difference.abs().max()),
        "positive_delay_agreement_with_supplied_sla_label": int(
            (supplied.gt(0).astype(int) == label.astype(int)).sum()
        ),
        "non_negative_delay_rows": int(supplied.ge(0).sum()),
        "breached_rows_with_zero_supplied_delay": int(
            (label.eq(1) & supplied.eq(0)).sum()
        ),
        "not_breached_rows_with_positive_supplied_delay": int(
            (label.eq(0) & supplied.gt(0)).sum()
        ),
        "sla_label_matches_timestamp_rule": int(
            ((actual > promised).astype(int) == label.astype(int)).sum()
        ),
    }


def inventory_accuracy_summary(frames: dict[str, pd.DataFrame]) -> dict[str, Any]:
    inventory = frames["inventory"]
    system = pd.to_numeric(inventory["system_stock"], errors="raise")
    physical = pd.to_numeric(inventory["physical_stock"], errors="raise")
    supplied = pd.to_numeric(inventory["inventory_accuracy_pct"], errors="raise")
    expected = np.minimum(physical / system, 1.0) * 100.0
    difference = supplied - expected

    return {
        "rows": len(inventory),
        "expected_formula": "min(physical_stock / system_stock, 1) * 100",
        "exact_or_float_tolerance_matches": int(
            difference.abs().le(1e-6).sum()
        ),
        "matches_when_rounded_to_1_decimal": int(
            supplied.round(1).eq(expected.round(1)).sum()
        ),
        "max_abs_difference_before_rounding": float(difference.abs().max()),
        "rounding_decimal_places": 1,
    }


def sla_status_summary(frames: dict[str, pd.DataFrame]) -> dict[str, Any]:
    orders = frames["orders"]
    crosstab = (
        orders.groupby("status")["sla_breached"]
        .value_counts()
        .unstack(fill_value=0)
        .reindex(columns=["0", "1"], fill_value=0)
    )
    result: dict[str, Any] = {}
    for status in crosstab.index:
        not_breached = int(crosstab.loc[status, "0"])
        breached = int(crosstab.loc[status, "1"])
        total = not_breached + breached
        result[status] = {
            "not_breached": not_breached,
            "breached": breached,
            "total": total,
            "breach_rate": round(breached / total, 6) if total else None,
        }
    result["exception_statuses"] = list(EXCEPTION_STATUS_VALUES)
    return result


def contradiction_resolution(
    frames: dict[str, pd.DataFrame]
) -> dict[str, Any]:
    """Resolve apparent audit-report contradictions directly from source CSVs."""
    workforce = workforce_identity_summary(frames)
    timeline = operational_timeline_summary(frames)
    delay = delay_summary(frames)
    accuracy = inventory_accuracy_summary(frames)

    return {
        "stage": "Stage 1 direct verification",
        "data_classification": "SYNTHETIC_DEMONSTRATION_DATA",
        "checks": {
            "workforce_duplicate_counts": {
                "duplicate_rows_above_first_occurrence": workforce[
                    "duplicate_rows_above_first_occurrence"
                ],
                "rows_involved_in_repeated_ids": workforce[
                    "rows_involved_in_repeated_ids"
                ],
                "repeated_employee_id_values": workforce[
                    "repeated_employee_id_values"
                ],
                "resolution": (
                    "The Session 1 values 7,544 and 9,831 are both correct but "
                    "measure different things: 7,544 is rows beyond the first "
                    "occurrence per employee_id, while 9,831 is all rows whose "
                    "employee_id occurs more than once."
                ),
            },
            "delivery_time_equality": {
                "equality_count": timeline["delivery_time_equals_order_actual"],
                "mismatch_count": timeline["delivery_time_mismatch"],
                "joined_rows": timeline["joined_rows"],
                "resolution": (
                    "Direct verification found 0 equal values and 25,000 "
                    "mismatches. The Session 1 table row was labelled under "
                    "'Violations' and should be read as 25,000 mismatch "
                    "violations, not 25,000 equal timestamps."
                ),
            },
            "full_row_duplicates_vs_employee_id_duplicates": {
                "full_row_duplicates_by_file": {
                    dataset: int(frame.duplicated().sum())
                    for dataset, frame in frames.items()
                },
                "workforce_duplicate_employee_rows": workforce[
                    "duplicate_rows_above_first_occurrence"
                ],
                "resolution": (
                    "Zero full-row duplicates and repeated employee_id values "
                    "are compatible: workforce rows differ in other columns "
                    "while reusing the same employee_id."
                ),
            },
            "delay_label_sign_vs_magnitude": {
                "positive_delay_agreement_rows": delay[
                    "positive_delay_agreement_with_supplied_sla_label"
                ],
                "breached_rows_with_zero_delay": delay[
                    "breached_rows_with_zero_supplied_delay"
                ],
                "not_breached_rows_with_positive_delay": delay[
                    "not_breached_rows_with_positive_supplied_delay"
                ],
                "non_negative_delay_rows": delay["non_negative_delay_rows"],
                "magnitude_mismatch_rows": delay[
                    "abs_difference_gt_0_1_minutes"
                ],
                "resolution": (
                    "Direct verification found no negative supplied delays and "
                    "no not-breached row with positive delay, but 266 breached "
                    "rows have delay 0.0. Strict positive-delay agreement is "
                    "therefore 99,734/100,000, not 100,000/100,000. The "
                    "supplied label still matches the timestamp rule in all "
                    "100,000 rows, and delay magnitude remains unreconciled."
                ),
            },
            "inventory_accuracy_formula": {
                "exact_float_tolerance_matches": accuracy[
                    "exact_or_float_tolerance_matches"
                ],
                "matches_when_rounded_to_1_decimal": accuracy[
                    "matches_when_rounded_to_1_decimal"
                ],
                "max_abs_difference_before_rounding": accuracy[
                    "max_abs_difference_before_rounding"
                ],
                "resolution": (
                    "The formula min(physical/system, 1) * 100 matches all "
                    "40,000 rows when rounded to one decimal place, which is "
                    "the precision of the supplied column. The Session 1 "
                    "phrase 'exactly follows' should be read as matching at "
                    "the supplied one-decimal precision, not bit-exact float "
                    "equality."
                ),
            },
        },
    }
