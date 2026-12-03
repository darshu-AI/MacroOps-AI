"""Order-level SLA monitoring over curated order data.

The SLA breach-rate denominator is the delivered cohort only
(DELIVERED_STATUS_COHORT_PROVISIONAL). Cancelled/Failed orders form the
exception cohort (EXCEPTION_COHORT_UNRESOLVED) and are reported separately;
no SLA rule is assumed for them (B-01/B-02 unresolved).

SLA completion uses orders.actual_delivery_time because the supplied
sla_breached label matches actual_delivery_time > promised_time in
100,000/100,000 rows (Stage 1 verified). delivery.csv.delivery_time is kept
separate and never substituted (B-03 unresolved).
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from macroops.data.schema import parse_datetime_series
from macroops.kpi.cohorts import split_order_cohorts

EXCEPTION_STATUSES = ("Cancelled", "Failed")


def sla_orders(orders: pd.DataFrame) -> pd.DataFrame:
    """Return order-level SLA frame with parsed timestamps and derived delay.

    Columns: order_id, store_id, status, sla_breached (supplied label
    preserved), order_time, promised_time, actual_delivery_time,
    timestamp_delay_minutes (derived), cohort, delivery_delay_minutes
    (supplied, unchanged), ops_record_coverage.
    """
    frame = orders.copy()
    promised = parse_datetime_series(frame["promised_time"])
    actual = parse_datetime_series(frame["actual_delivery_time"])
    frame["timestamp_delay_minutes"] = (
        (actual - promised).dt.total_seconds() / 60.0
    ).round(4)
    cohort = split_order_cohorts(frame)
    frame["sla_cohort"] = pd.Series(
        [
            "EXCEPTION_COHORT_UNRESOLVED" if idx in cohort["exception"].index
            else "DELIVERED_STATUS_COHORT_PROVISIONAL"
            for idx in frame.index
        ],
        index=frame.index,
    )
    return frame


def sla_summary(orders: pd.DataFrame) -> dict[str, Any]:
    frame = sla_orders(orders)
    delivered = frame[frame["sla_cohort"] == "DELIVERED_STATUS_COHORT_PROVISIONAL"]
    exception = frame[frame["sla_cohort"] == "EXCEPTION_COHORT_UNRESOLVED"]
    label = pd.to_numeric(delivered["sla_breached"], errors="coerce")

    by_status = (
        frame.assign(sla_breached=pd.to_numeric(frame["sla_breached"], errors="coerce"))
        .groupby("status")["sla_breached"]
        .agg(["count", "sum"])
        .rename(columns={"count": "total", "sum": "breached"})
    )
    by_status["breach_rate"] = (by_status["breached"] / by_status["total"]).round(6)

    return {
        "total_orders": int(len(frame)),
        "delivered_cohort_size": int(len(delivered)),
        "exception_cohort_size": int(len(exception)),
        "sla_breached_count": int(label.eq(1).sum()),
        "sla_breach_rate": round(float(label.eq(1).mean()), 6) if len(delivered) else None,
        "sla_on_time_rate": round(float(label.eq(0).mean()), 6) if len(delivered) else None,
        "breach_rate_by_status": {
            str(status): {
                "total": int(row["total"]),
                "breached": int(row["breached"]),
                "breach_rate": None if status in EXCEPTION_STATUSES else float(row["breach_rate"]),
            }
            for status, row in by_status.iterrows()
        },
        "cohort_note": (
            "Breach rate uses the delivered cohort only. "
            "Cancelled/Failed orders are excluded (B-01/B-02 unresolved)."
        ),
    }


def filter_sla_orders(
    orders: pd.DataFrame,
    stores: list[str] | None = None,
    statuses: list[str] | None = None,
    cohorts: list[str] | None = None,
    breached_only: bool | None = None,
    from_order_time: str | None = None,
    to_order_time: str | None = None,
) -> pd.DataFrame:
    """Apply store/status/cohort/breach/time-window filters to the SLA frame."""
    frame = sla_orders(orders)
    if stores:
        frame = frame[frame["store_id"].isin(stores)]
    if statuses:
        frame = frame[frame["status"].isin(statuses)]
    if cohorts:
        frame = frame[frame["sla_cohort"].isin(cohorts)]
    if breached_only is True:
        label = pd.to_numeric(frame["sla_breached"], errors="coerce")
        frame = frame[label.eq(1)]
    elif breached_only is False:
        label = pd.to_numeric(frame["sla_breached"], errors="coerce")
        frame = frame[label.eq(0)]
    if from_order_time:
        frame = frame[frame["order_time"] >= from_order_time]
    if to_order_time and len(to_order_time) == 10:
        next_day = pd.Timestamp(to_order_time) + pd.Timedelta(days=1)
        frame = frame[frame["order_time"] < next_day.date().isoformat()]
    elif to_order_time:
        frame = frame[frame["order_time"] <= to_order_time]
    return frame.reset_index(drop=True)
