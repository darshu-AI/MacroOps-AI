"""Order cohorts for Stage 2 P0.

Stage 1 leaves the SLA treatment of Cancelled and Failed orders unresolved
(B-01/B-02) and marks them EXCEPTION_COHORT_UNRESOLVED. This module therefore
never merges the exception cohort into the SLA denominator; it is reported
separately and excluded from all authoritative SLA KPIs.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from macroops.constants import EXCEPTION_STATUS_VALUES

DELIVERED_COHORT_LABEL = "DELIVERED_STATUS_COHORT_PROVISIONAL"
EXCEPTION_COHORT_LABEL = "EXCEPTION_COHORT_UNRESOLVED"


def is_exception_status(series: pd.Series) -> pd.Series:
    return series.isin(EXCEPTION_STATUS_VALUES)


def split_order_cohorts(orders: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Split orders into delivered and exception cohorts.

    Uses the curated provisional cohort column when present, otherwise derives
    it from `status` (Cancelled/Failed = exception cohort). Returns both frames
    plus a summary dictionary.
    """
    cohort_column = "sla_status_cohort_provisional"
    if cohort_column in orders.columns:
        mask_exception = orders[cohort_column] == EXCEPTION_COHORT_LABEL
    else:
        mask_exception = is_exception_status(orders["status"])

    exception_orders = orders[mask_exception].copy()
    delivered_orders = orders[~mask_exception].copy()

    summary: dict[str, Any] = {
        "total_orders": int(len(orders)),
        "delivered_cohort_size": int(len(delivered_orders)),
        "exception_cohort_size": int(len(exception_orders)),
        "exception_statuses": sorted(EXCEPTION_STATUS_VALUES),
    }
    return {
        "delivered": delivered_orders,
        "exception": exception_orders,
        "summary": summary,
    }


def cohort_summary(orders: pd.DataFrame) -> dict[str, Any]:
    return split_order_cohorts(orders)["summary"]
