"""KPI calculations for the Operations Dashboard and SLA Monitoring.

All computations are read-only and deterministic (no wall-clock dependency).
Cancelled/Failed orders live in the exception cohort and are excluded from the
authoritative SLA denominator (B-01/B-02 unresolved).
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from macroops.constants import EXCEPTION_STATUS_VALUES
from macroops.data.schema import parse_datetime_series
from macroops.kpi.cohorts import split_order_cohorts

MINUTES_PER_SECOND = 60.0


def _as_minutes(td: pd.Series) -> pd.Series:
    return td.dt.total_seconds() / MINUTES_PER_SECOND


def order_volume_kpis(orders: pd.DataFrame) -> dict[str, Any]:
    cohorts = split_order_cohorts(orders)
    delivered = cohorts["delivered"]
    exception = cohorts["exception"]

    status_counts = orders["status"].value_counts(dropna=False).to_dict()
    coverage = orders["ops_record_coverage"].value_counts(dropna=False).to_dict() \
        if "ops_record_coverage" in orders.columns else {}

    return {
        "total_orders": int(len(orders)),
        "delivered_cohort_size": int(len(delivered)),
        "exception_cohort_size": int(len(exception)),
        "orders_by_status": {str(k): int(v) for k, v in status_counts.items()},
        "orders_with_both_picking_and_delivery": int(
            coverage.get("BOTH_PICKING_DELIVERY", 0)
        ),
        "orders_order_only": int(coverage.get("ORDER_ONLY", 0)),
        "exception_statuses": sorted(str(s) for s in EXCEPTION_STATUS_VALUES),
    }


def delivery_performance_kpis(orders: pd.DataFrame) -> dict[str, Any]:
    cohorts = split_order_cohorts(orders)
    delivered = cohorts["delivered"]

    promised = parse_datetime_series(delivered["promised_time"])
    actual = parse_datetime_series(delivered["actual_delivery_time"])
    delay_minutes = _as_minutes(actual - promised)

    supplied = pd.to_numeric(delivered["delivery_delay_minutes"], errors="coerce")
    label = pd.to_numeric(delivered["sla_breached"], errors="coerce").astype("Int64")

    breached = int(label.eq(1).sum())
    not_breached = int(label.eq(0).sum())
    total = int(len(delivered))

    return {
        "delivered_cohort_size": total,
        "sla_breached_count": breached,
        "sla_not_breached_count": not_breached,
        "sla_breach_rate": round(breached / total, 6) if total else None,
        "sla_on_time_rate": round(not_breached / total, 6) if total else None,
        "avg_timestamp_delay_minutes": round(float(delay_minutes.mean()), 4) if total else None,
        "min_timestamp_delay_minutes": round(float(delay_minutes.min()), 4) if total else None,
        "max_timestamp_delay_minutes": round(float(delay_minutes.max()), 4) if total else None,
        "avg_supplied_delay_minutes": round(float(supplied.mean()), 4) if total else None,
        "delay_rows_mismatch_supplied_gt_0_1min": int(
            delivered["delay_magnitude_mismatch_gt_0_1min"].eq(True).sum()
        )
        if "delay_magnitude_mismatch_gt_0_1min" in delivered.columns
        else None,
        "sla_label_matches_timestamp_rule_count": int(
            delivered["sla_label_matches_timestamp_rule"].eq(True).sum()
        )
        if "sla_label_matches_timestamp_rule" in delivered.columns
        else None,
        "cohort_note": (
            "Denominator is the delivered cohort only. Cancelled/Failed orders "
            "are held in EXCEPTION_COHORT_UNRESOLVED (B-01/B-02 unresolved)."
        ),
    }




def picking_kpis(picking: pd.DataFrame, orders: pd.DataFrame) -> dict[str, Any]:
    pick_start = parse_datetime_series(picking["pick_start"])
    pick_end = parse_datetime_series(picking["pick_end"])
    duration = _as_minutes(pick_end - pick_start)

    items_picked = pd.to_numeric(picking["items_picked"], errors="coerce")
    items_missing = pd.to_numeric(picking["items_missing"], errors="coerce")

    missing_present = int(items_missing.gt(0).sum())
    total = int(len(picking))

    order_item_count = orders.set_index("order_id")["item_count"]
    item_count = pd.to_numeric(picking["order_id"].map(order_item_count), errors="coerce")
    reconciled = (
        bool(items_picked.add(items_missing).eq(item_count).all())
        if item_count.notna().all()
        else None
    )

    return {
        "picking_records": total,
        "avg_pick_duration_minutes": round(float(duration.mean()), 4) if total else None,
        "max_pick_duration_minutes": round(float(duration.max()), 4) if total else None,
        "orders_with_missing_items": missing_present,
        "missing_items_rate": round(missing_present / total, 6) if total else None,
        "total_items_missing": int(items_missing.sum()),
        "item_reconciliation_all_orders": reconciled,
        "coverage_note": (
            "Only 25,000 of 100,000 orders have picking records (Stage 1 verified)."
        ),
    }


def inventory_kpis(inventory: pd.DataFrame, discrepancy_threshold_units: float = 10.0) -> dict[str, Any]:
    system = pd.to_numeric(inventory["system_stock"], errors="coerce")
    physical = pd.to_numeric(inventory["physical_stock"], errors="coerce")
    supplied_accuracy = pd.to_numeric(inventory["inventory_accuracy_pct"], errors="coerce")
    variance = pd.to_numeric(inventory["stock_variance"], errors="coerce")

    stockout_rows = inventory["stockout"].str.upper().eq("YES")
    discrepancy = variance.abs().gt(discrepancy_threshold_units)

    return {
        "inventory_rows": int(len(inventory)),
        "distinct_stores": int(inventory["store_id"].nunique()),
        "distinct_skus": int(inventory["sku_id"].nunique()),
        "mean_inventory_accuracy_pct": round(float(supplied_accuracy.mean()), 4),
        "stockout_rows": int(stockout_rows.sum()),
        "zero_physical_stock_rows": int(physical.eq(0).sum()),
        "discrepancy_threshold_units": float(discrepancy_threshold_units),
        "discrepancy_rows": int(discrepancy.sum()),
        "negative_variance_rows": int(variance.lt(0).sum()),
        "max_abs_variance_units": float(variance.abs().max()),
        "note": (
            "Discrepancy threshold is provisional (B-09 unresolved); default "
            "10 units mirrors the PDF UAT example."
        ),
    }


def operational_timeline_kpis(
    orders: pd.DataFrame, picking: pd.DataFrame, delivery: pd.DataFrame
) -> dict[str, Any]:
    joined = (
        orders[["order_id", "order_time", "promised_time", "actual_delivery_time"]]
        .merge(picking[["order_id", "pick_start", "pick_end"]], on="order_id", how="inner")
        .merge(delivery[["order_id", "assignment_time", "delivery_time"]], on="order_id", how="inner")
    )

    pick_end = parse_datetime_series(joined["pick_end"])
    assignment = parse_datetime_series(joined["assignment_time"])
    delivery_time = parse_datetime_series(joined["delivery_time"])
    actual = parse_datetime_series(joined["actual_delivery_time"])

    return {
        "joined_operational_rows": int(len(joined)),
        "pick_end_after_assignments": int((pick_end > assignment).sum()),
        "delivery_time_equals_order_actual": int((delivery_time == actual).sum()),
        "delivery_time_mismatch": int((delivery_time != actual).sum()),
        "note": (
            "Timeline flags are preserved as found; no correction applied "
            "(B-03/B-05 unresolved)."
        ),
    }


def dashboard_kpis(frames: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """All dashboard KPIs in one payload (single source of truth for the UI)."""
    return {
        "order_volume": order_volume_kpis(frames["orders"]),
        "delivery_performance": delivery_performance_kpis(frames["orders"]),
        "picking": picking_kpis(frames["picking"], frames["orders"]),
        "inventory": inventory_kpis(frames["inventory"]),
        "operational_timeline": operational_timeline_kpis(
            frames["orders"], frames["picking"], frames["delivery"]
        ),
        "data_classification": "SYNTHETIC_DEMONSTRATION_DATA",
    }
