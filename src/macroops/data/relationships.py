"""Stage 1 relationship validation using direct source-level checks."""

from typing import Any

import pandas as pd

from .coverage import order_coverage_summary


def validate_relationships(frames: dict[str, pd.DataFrame]) -> dict[str, Any]:
    coverage = order_coverage_summary(frames)
    order_stores = set(frames["orders"]["store_id"])
    inventory_stores = set(frames["inventory"]["store_id"])
    workforce_stores = set(frames["workforce"]["store_id"])
    employee_ids = set(frames["workforce"]["employee_id"])

    picker_matches = int(frames["picking"]["picker_id"].isin(employee_ids).sum())
    rider_matches = int(frames["delivery"]["rider_id"].isin(employee_ids).sum())

    checks = [
        {
            "check": "orders.order_id unique",
            "observed": int(frames["orders"]["order_id"].nunique()),
            "expected": coverage["total_orders"],
            "status": "PASS"
            if frames["orders"]["order_id"].is_unique
            else "FAIL",
        },
        {
            "check": "picking.order_id unique",
            "observed": int(frames["picking"]["order_id"].nunique()),
            "expected": len(frames["picking"]),
            "status": "PASS"
            if frames["picking"]["order_id"].is_unique
            else "FAIL",
        },
        {
            "check": "delivery.order_id unique",
            "observed": int(frames["delivery"]["order_id"].nunique()),
            "expected": len(frames["delivery"]),
            "status": "PASS"
            if frames["delivery"]["order_id"].is_unique
            else "FAIL",
        },
        {
            "check": "inventory (store_id, sku_id) unique",
            "observed": int(
                frames["inventory"][["store_id", "sku_id"]]
                .drop_duplicates()
                .shape[0]
            ),
            "expected": len(frames["inventory"]),
            "status": "PASS"
            if not frames["inventory"][["store_id", "sku_id"]].duplicated().any()
            else "FAIL",
        },
        {
            "check": "picking orphans",
            "observed": coverage["picking_orphans"],
            "expected": 0,
            "status": "PASS" if coverage["picking_orphans"] == 0 else "FAIL",
        },
        {
            "check": "delivery orphans",
            "observed": coverage["delivery_orphans"],
            "expected": 0,
            "status": "PASS" if coverage["delivery_orphans"] == 0 else "FAIL",
        },
        {
            "check": "order stores present in inventory",
            "observed": len(order_stores & inventory_stores),
            "expected": len(order_stores),
            "status": "PASS"
            if order_stores <= inventory_stores
            else "FAIL",
        },
        {
            "check": "order stores present in workforce",
            "observed": len(order_stores & workforce_stores),
            "expected": len(order_stores),
            "status": "PASS"
            if order_stores <= workforce_stores
            else "FAIL",
        },
        {
            "check": "picker_id direct employee_id matches",
            "observed": picker_matches,
            "expected": "CONFIRM_CROSSWALK",
            "status": "UNRESOLVED"
            if picker_matches == 0
            else "REVIEW_REQUIRED",
        },
        {
            "check": "rider_id direct employee_id matches",
            "observed": rider_matches,
            "expected": "CONFIRM_CROSSWALK",
            "status": "UNRESOLVED"
            if rider_matches == 0
            else "REVIEW_REQUIRED",
        },
    ]

    return {
        "stage": "Stage 1 direct verification",
        "data_classification": "SYNTHETIC_DEMONSTRATION_DATA",
        "coverage": coverage,
        "checks": checks,
        "note": (
            "Coverage gaps are preserved with flags. No missing operational "
            "rows were imputed and no workforce crosswalk was inferred."
        ),
    }
