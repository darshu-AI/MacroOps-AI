"""Reconcile dashboard KPIs against independently aggregated SQLite values."""

from __future__ import annotations

from typing import Any

import pandas as pd

from macroops.kpi.calculator import dashboard_kpis


def reconcile_pandas_vs_sqlite(frames: dict[str, pd.DataFrame], con) -> dict[str, Any]:
    pandas_values = dashboard_kpis(frames)

    def aggregate(query: str) -> dict:
        cursor = con.execute(query)
        return dict(zip((column[0] for column in cursor.description), cursor.fetchone()))

    volume = aggregate("""
        SELECT COUNT(*) AS total_orders,
               SUM(ops_record_coverage = 'BOTH_PICKING_DELIVERY') AS orders_with_both_picking_and_delivery,
               SUM(ops_record_coverage = 'ORDER_ONLY') AS orders_order_only,
               SUM(status IN ('Cancelled', 'Failed')) AS exception_cohort_size
        FROM orders_curated
    """)
    volume["orders_by_status"] = dict(con.execute(
        "SELECT status, COUNT(*) FROM orders_curated GROUP BY status"
    ))
    sqlite_values = {
        "order_volume": volume,
        "delivery_performance": aggregate("""
            SELECT COUNT(*) AS delivered_cohort_size,
                   SUM(sla_breached) AS sla_breached_count,
                   ROUND(AVG(sla_breached), 6) AS sla_breach_rate,
                   ROUND(AVG((julianday(actual_delivery_time) - julianday(promised_time)) * 1440), 4)
                       AS avg_timestamp_delay_minutes,
                   SUM(CAST(sla_breached AS INTEGER) = (actual_delivery_time > promised_time))
                       AS sla_label_matches_timestamp_rule_count
            FROM orders_curated WHERE status NOT IN ('Cancelled', 'Failed')
        """),
        "picking": aggregate("""
            SELECT COUNT(*) AS picking_records,
                   SUM(CAST(items_missing AS INTEGER) > 0) AS orders_with_missing_items,
                   SUM(items_missing) AS total_items_missing,
                   MIN(COALESCE(items_picked + items_missing = CAST(item_count AS INTEGER), 0))
                       AS item_reconciliation_all_orders
            FROM picking_curated LEFT JOIN orders_curated USING (order_id)
        """),
        "inventory": aggregate("""
            SELECT COUNT(*) AS inventory_rows, COUNT(DISTINCT store_id) AS distinct_stores,
                   COUNT(DISTINCT sku_id) AS distinct_skus,
                   ROUND(AVG(inventory_accuracy_pct), 4) AS mean_inventory_accuracy_pct,
                   SUM(UPPER(stockout) = 'YES') AS stockout_rows,
                   SUM(ABS(stock_variance) > 10) AS discrepancy_rows,
                   SUM(CAST(stock_variance AS REAL) < 0) AS negative_variance_rows
            FROM inventory_curated
        """),
        "operational_timeline": aggregate("""
            SELECT COUNT(*) AS joined_operational_rows,
                   SUM(pick_end > assignment_time) AS pick_end_after_assignments,
                   SUM(delivery_time = actual_delivery_time) AS delivery_time_equals_order_actual,
                   SUM(delivery_time != actual_delivery_time) AS delivery_time_mismatch
            FROM orders_curated JOIN picking_curated USING (order_id)
            JOIN delivery_curated USING (order_id)
        """),
    }
    checks = {}
    for group, values in sqlite_values.items():
        pandas_group = pandas_values[group]
        checks[group] = {
            "pandas": pandas_group,
            "sqlite": values,
            "all_pass": all(pandas_group[key] == value for key, value in values.items()),
        }
    return {"checks": checks, "reconciled": all(group["all_pass"] for group in checks.values())}
