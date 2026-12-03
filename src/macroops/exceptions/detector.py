"""Rule-based exception detection over curated MacroOps data.

All rules are read-only and deterministic. Rule enablement and thresholds come
from configs/exceptions.yaml; all values are provisional pending confirmation
of business rule B-09. Detected exceptions are returned as records; the
resolution log (resolution_log.py) owns status transitions.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from macroops.data.schema import parse_datetime_series
from macroops.exceptions.rules import load_exception_rules

EXCEPTION_STATUSES = ("Cancelled", "Failed")
RULE_SEVERITY_DEFAULTS = {
    "sla_breach": "high",
    "sla_near_miss": "medium",
    "inventory_discrepancy": "high",
    "stockout": "critical",
    "missing_items": "medium",
    "timeline_anomaly_pick_before_assign": "low",
    "timeline_anomaly_delivery_time_authority": "info",
    "exception_cohort_order": "high",
}


def _snapshot_as_of(orders: pd.DataFrame) -> pd.Timestamp:
    return parse_datetime_series(orders["order_time"]).max()


def _exception_id(rule: str, entity_type: str, entity_key: str) -> str:
    return f"EXC-{rule.upper()}-{entity_type.upper()}-{entity_key}"


def _detail(rule: str, row: pd.Series) -> str:
    if rule == "sla_breach":
        return "SLA breached (supplied label sla_breached=1; actual > promised)."
    if rule == "sla_near_miss":
        return "Historical near miss: completed on time within the configured window before the promise."
    if rule == "inventory_discrepancy":
        return f"Recorded stock variance: {row['stock_variance']} units."
    if rule == "stockout":
        return "Physical stock is zero."
    if rule == "missing_items":
        return f"Missing items in pick: {row['items_missing']}."
    if rule == "exception_cohort_order":
        return f"{row['status']} order excluded from the delivered SLA cohort."
    if rule == "timeline_anomaly_pick_before_assign":
        return "Rider assignment precedes the end of picking."
    if rule == "timeline_anomaly_delivery_time_authority":
        return "Delivery record and order completion timestamps differ."
    raise ValueError(f"Unknown exception rule: {rule}")


def detect_exceptions(
    frames: dict[str, pd.DataFrame], rules_config: dict[str, Any] | None = None
) -> list[dict[str, Any]]:
    """Run every enabled exception rule and return a list of exception records.

    Each record: exception_id, rule, severity, entity_type, entity_id,
    order_id, store_id, detail, detected_at, status.
    """
    config = rules_config or load_exception_rules()
    rules_cfg = config.get("exception_rules", {})
    # Older configurations can still supply the original window and severity.
    if "sla_at_risk" in rules_cfg and "sla_near_miss" not in rules_cfg:
        rules_cfg = {**rules_cfg, "sla_near_miss": rules_cfg["sla_at_risk"]}
    orders = frames["orders"]
    inventory = frames["inventory"]
    picking = frames["picking"]
    delivery = frames["delivery"]

    as_of = _snapshot_as_of(orders)
    exceptions: list[dict[str, Any]] = []

    # --- SLA rules (order level) ---
    promised = parse_datetime_series(orders["promised_time"])
    actual = parse_datetime_series(orders["actual_delivery_time"])
    delay = (actual - promised).dt.total_seconds() / 60.0
    label = pd.to_numeric(orders["sla_breached"], errors="coerce")
    exception_mask = orders["status"].isin(EXCEPTION_STATUSES)
    delivered_mask = orders["status"].isin(["Delivered_Late", "Delivered_On_Time"])
    near_miss_window = float(
        rules_cfg.get("sla_near_miss", {}).get("max_minutes_until_promise", 60)
    )

    if rules_cfg.get("sla_breach", {}).get("enabled", False):
        sub = orders[delivered_mask & label.eq(1)]
        for _, row in sub.iterrows():
            exceptions.append(
                {
                    "exception_id": _exception_id("sla_breach", "order", row["order_id"]),
                    "rule": "sla_breach",
                    "severity": RULE_SEVERITY_DEFAULTS["sla_breach"],
                    "entity_type": "order",
                    "entity_id": row["order_id"],
                    "order_id": row["order_id"],
                    "store_id": row["store_id"],
                    "detail": _detail("sla_breach", row),
                    "detected_at": as_of.isoformat(),
                    "status": "OPEN",
                }
            )

    if rules_cfg.get("sla_near_miss", {}).get("enabled", False):
        sub = orders[orders["status"].eq("Delivered_On_Time") & label.eq(0)
                     & delay.between(-near_miss_window, 0)]
        for _, row in sub.iterrows():
            exceptions.append(
                {
                    # Keep stable IDs so saved notes and resolutions survive the rename.
                    "exception_id": _exception_id("sla_at_risk", "order", row["order_id"]),
                    "rule": "sla_near_miss",
                    "severity": RULE_SEVERITY_DEFAULTS["sla_near_miss"],
                    "entity_type": "order",
                    "entity_id": row["order_id"],
                    "order_id": row["order_id"],
                    "store_id": row["store_id"],
                    "detail": _detail("sla_near_miss", row),
                    "detected_at": as_of.isoformat(),
                    "status": "OPEN",
                }
            )

    if rules_cfg.get("exception_cohort_order", {}).get("enabled", False):
        sub = orders[exception_mask]
        for _, row in sub.iterrows():
            exceptions.append(
                {
                    "exception_id": _exception_id(
                        "exception_cohort", "order", row["order_id"]
                    ),
                    "rule": "exception_cohort_order",
                    "severity": RULE_SEVERITY_DEFAULTS["exception_cohort_order"],
                    "entity_type": "order",
                    "entity_id": row["order_id"],
                    "order_id": row["order_id"],
                    "store_id": row["store_id"],
                    "detail": _detail("exception_cohort_order", row),
                    "detected_at": as_of.isoformat(),
                    "status": "OPEN",
                }
            )
    # --- Inventory rules ---
    variance = pd.to_numeric(inventory["stock_variance"], errors="coerce")
    threshold = float(
        rules_cfg.get("inventory_discrepancy", {}).get("discrepancy_threshold_units", 10.0)
    )

    if rules_cfg.get("inventory_discrepancy", {}).get("enabled", False):
        sub = inventory[variance.abs().gt(threshold)]
        for _, row in sub.iterrows():
            key = f"{row['store_id']}|{row['sku_id']}"
            exceptions.append(
                {
                    "exception_id": _exception_id("inventory_discrepancy", "inventory", key),
                    "rule": "inventory_discrepancy",
                    "severity": RULE_SEVERITY_DEFAULTS["inventory_discrepancy"],
                    "entity_type": "inventory",
                    "entity_id": key,
                    "order_id": None,
                    "store_id": row["store_id"],
                    "detail": _detail("inventory_discrepancy", row),
                    "detected_at": as_of.isoformat(),
                    "status": "OPEN",
                }
            )

    if rules_cfg.get("stockout", {}).get("enabled", False):
        sub = inventory[pd.to_numeric(inventory["physical_stock"], errors="coerce").eq(0)]
        for _, row in sub.iterrows():
            key = f"{row['store_id']}|{row['sku_id']}"
            exceptions.append(
                {
                    "exception_id": _exception_id("stockout", "inventory", key),
                    "rule": "stockout",
                    "severity": RULE_SEVERITY_DEFAULTS["stockout"],
                    "entity_type": "inventory",
                    "entity_id": key,
                    "order_id": None,
                    "store_id": row["store_id"],
                    "detail": _detail("stockout", row),
                    "detected_at": as_of.isoformat(),
                    "status": "OPEN",
                }
            )

    # --- Picking rules ---
    items_missing = pd.to_numeric(picking["items_missing"], errors="coerce")

    if rules_cfg.get("missing_items", {}).get("enabled", False):
        sub = picking[items_missing.gt(0)]
        for _, row in sub.iterrows():
            exceptions.append(
                {
                    "exception_id": _exception_id("missing_items", "order", row["order_id"]),
                    "rule": "missing_items",
                    "severity": RULE_SEVERITY_DEFAULTS["missing_items"],
                    "entity_type": "order",
                    "entity_id": row["order_id"],
                    "order_id": row["order_id"],
                    "store_id": None,
                    "detail": _detail("missing_items", row),
                    "detected_at": as_of.isoformat(),
                    "status": "OPEN",
                }
            )



    # --- Operational timeline rules (joined orders-picking-delivery) ---
    joined = (
        orders[["order_id", "order_time", "actual_delivery_time"]]
        .merge(picking[["order_id", "pick_end"]], on="order_id", how="inner")
        .merge(
            delivery[["order_id", "assignment_time", "delivery_time"]],
            on="order_id",
            how="inner",
        )
    )
    pick_end = parse_datetime_series(joined["pick_end"])
    assignment = parse_datetime_series(joined["assignment_time"])
    delivery_time = parse_datetime_series(joined["delivery_time"])
    actual_delivery = parse_datetime_series(joined["actual_delivery_time"])

    if rules_cfg.get("timeline_anomaly_pick_before_assign", {}).get("enabled", False):
        sub = joined[pick_end.gt(assignment)]
        for _, row in sub.iterrows():
            exceptions.append(
                {
                    "exception_id": _exception_id(
                        "timeline_anomaly_pick_before_assign", "order", row["order_id"]
                    ),
                    "rule": "timeline_anomaly_pick_before_assign",
                    "severity": RULE_SEVERITY_DEFAULTS[
                        "timeline_anomaly_pick_before_assign"
                    ],
                    "entity_type": "order",
                    "entity_id": row["order_id"],
                    "order_id": row["order_id"],
                    "store_id": None,
                    "detail": _detail("timeline_anomaly_pick_before_assign", row),
                    "detected_at": as_of.isoformat(),
                    "status": "OPEN",
                }
            )

    if rules_cfg.get(
        "timeline_anomaly_delivery_time_authority", {}
    ).get("enabled", False):
        sub = joined[delivery_time.ne(actual_delivery)]
        for _, row in sub.iterrows():
            exceptions.append(
                {
                    "exception_id": _exception_id(
                        "timeline_anomaly_delivery_time_authority", "order", row["order_id"]
                    ),
                    "rule": "timeline_anomaly_delivery_time_authority",
                    "severity": RULE_SEVERITY_DEFAULTS[
                        "timeline_anomaly_delivery_time_authority"
                    ],
                    "entity_type": "order",
                    "entity_id": row["order_id"],
                    "order_id": row["order_id"],
                    "store_id": None,
                    "detail": _detail("timeline_anomaly_delivery_time_authority", row),
                    "detected_at": as_of.isoformat(),
                    "status": "OPEN",
                }
            )

    for record in exceptions:
        record["severity"] = rules_cfg[record["rule"]].get("severity", record["severity"])
    exceptions.sort(key=lambda r: (r["rule"], r["entity_id"]))
    return exceptions


def exception_summary(exceptions: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate exception records by rule and severity."""
    by_rule: dict[str, int] = {}
    by_severity: dict[str, int] = {}
    by_status: dict[str, int] = {}
    for record in exceptions:
        by_rule[record["rule"]] = by_rule.get(record["rule"], 0) + 1
        by_severity[record["severity"]] = by_severity.get(record["severity"], 0) + 1
        by_status[record["status"]] = by_status.get(record["status"], 0) + 1
    return {
        "total": len(exceptions),
        "by_rule": dict(sorted(by_rule.items())),
        "by_severity": dict(sorted(by_severity.items())),
        "by_status": dict(sorted(by_status.items())),
    }
