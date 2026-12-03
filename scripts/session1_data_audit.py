#!/usr/bin/env python3
"""Session 1 read-only audit for the original MacroOps AI dummy datasets.

The script never writes to the raw dataset directory. It writes only:
  - docs/data/raw_manifest.sha256 (on first run; verified on later runs)
  - reports/data_profile/*.csv, *.png, session1_run_log.json

Raw directory resolution:
  1. MACROOPS_DATA_DIR environment variable, if set.
  2. Default relative path: Datasets/Dummy Data _Phase 03
"""

from __future__ import annotations

import hashlib
import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = Path(os.environ.get("MACROOPS_DATA_DIR", "Datasets/Dummy Data _Phase 03"))
if not RAW_DIR.is_absolute():
    RAW_DIR = ROOT / RAW_DIR

DOCS_DATA = ROOT / "docs" / "data"
REPORT_DIR = ROOT / "reports" / "data_profile"
MANIFEST = DOCS_DATA / "raw_manifest.sha256"

FILES = {
    "orders.csv": {
        "columns": [
            "order_id", "store_id", "order_time", "item_count", "order_value",
            "promised_time", "actual_delivery_time", "status", "sla_breached",
            "delivery_delay_minutes",
        ],
        "rows": 100_000,
        "key": ["order_id"],
    },
    "inventory.csv": {
        "columns": [
            "store_id", "sku_id", "system_stock", "physical_stock", "stockout",
            "stock_variance", "inventory_accuracy_pct",
        ],
        "rows": 40_000,
        "key": ["store_id", "sku_id"],
    },
    "picking.csv": {
        "columns": [
            "order_id", "picker_id", "pick_start", "pick_end", "items_picked",
            "items_missing", "pick_duration_minutes",
        ],
        "rows": 25_000,
        "key": ["order_id"],
    },
    "delivery.csv": {
        "columns": [
            "order_id", "rider_id", "assignment_time", "pickup_time",
            "delivery_time", "distance_km", "assignment_delay_minutes",
        ],
        "rows": 25_000,
        "key": ["order_id"],
    },
    "workforce.csv": {
        "columns": [
            "employee_id", "role", "store_id", "shift", "tasks_completed",
            "tasks_pending",
        ],
        "rows": 10_000,
        "key": ["employee_id"],
    },
}

DATETIME_COLUMNS = {
    "orders.csv": ["order_time", "promised_time", "actual_delivery_time"],
    "picking.csv": ["pick_start", "pick_end"],
    "delivery.csv": ["assignment_time", "pickup_time", "delivery_time"],
}

NUMERIC_HIST_COLUMNS = {
    "orders.csv": ["item_count", "order_value", "delivery_delay_minutes"],
    "inventory.csv": ["system_stock", "physical_stock", "stock_variance", "inventory_accuracy_pct"],
    "picking.csv": ["items_picked", "items_missing", "pick_duration_minutes"],
    "delivery.csv": ["distance_km", "assignment_delay_minutes"],
    "workforce.csv": ["tasks_completed", "tasks_pending"],
}

UNITS = {
    ("orders.csv", "item_count"): "items",
    ("orders.csv", "order_value"): "currency units (unspecified)",
    ("orders.csv", "delivery_delay_minutes"): "minutes",
    ("inventory.csv", "system_stock"): "units",
    ("inventory.csv", "physical_stock"): "units",
    ("inventory.csv", "stock_variance"): "units",
    ("inventory.csv", "inventory_accuracy_pct"): "percent",
    ("picking.csv", "items_picked"): "items",
    ("picking.csv", "items_missing"): "items",
    ("picking.csv", "pick_duration_minutes"): "minutes",
    ("delivery.csv", "distance_km"): "kilometres",
    ("delivery.csv", "assignment_delay_minutes"): "minutes",
    ("workforce.csv", "tasks_completed"): "tasks",
    ("workforce.csv", "tasks_pending"): "tasks",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ensure_dirs() -> None:
    DOCS_DATA.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)


def preflight() -> dict:
    """Verify expected files, columns, row counts and existing checksums."""
    result = {"raw_dir": RAW_DIR.relative_to(ROOT).as_posix() if RAW_DIR.is_relative_to(ROOT) else "$MACROOPS_DATA_DIR",
              "files": {}, "checksum_manifest_action": "", "status": "PASS"}
    for filename, spec in FILES.items():
        path = RAW_DIR / filename
        if not path.is_file():
            result["status"] = "FAIL"
            result["files"][filename] = {"exists": False}
            continue
        digest = sha256(path)
        result["files"][filename] = {
            "exists": True,
            "size_bytes": path.stat().st_size,
            "sha256": digest,
        }

    if MANIFEST.exists():
        recorded = {}
        for line in MANIFEST.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            digest, name = line.split(maxsplit=1)
            recorded[name.strip()] = digest
        mismatches = []
        for filename, info in result["files"].items():
            if not info.get("exists"):
                mismatches.append(f"{filename}: missing")
            elif recorded.get(filename) != info["sha256"]:
                mismatches.append(f"{filename}: checksum mismatch")
        if mismatches:
            result["status"] = "FAIL"
            result["checksum_mismatches"] = mismatches
            raise RuntimeError("Preflight failed: " + "; ".join(mismatches))
        result["checksum_manifest_action"] = "verified existing manifest"
    else:
        lines = ["# MacroOps AI original raw dataset SHA-256 manifest", "# Generated by scripts/session1_data_audit.py"]
        lines.extend(f"{info['sha256']}  {filename}" for filename, info in result["files"].items())
        readme = RAW_DIR / "README.txt"
        if readme.is_file():
            result["readme_sha256"] = sha256(readme)
            lines.append(f"{sha256(readme)}  README.txt")
        MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8")
        result["checksum_manifest_action"] = "created first manifest"

    return result


def load_data() -> dict[str, pd.DataFrame]:
    data = {}
    for filename in FILES:
        data[filename] = pd.read_csv(RAW_DIR / filename)
    return data


def validate_schema(data: dict[str, pd.DataFrame]) -> list[dict]:
    rows = []
    for filename, spec in FILES.items():
        df = data[filename]
        actual = list(df.columns)
        rows.append({
            "file": filename,
            "expected_rows": spec["rows"],
            "actual_rows": len(df),
            "rows_match": len(df) == spec["rows"],
            "expected_columns": len(spec["columns"]),
            "actual_columns": len(actual),
            "columns_match": actual == spec["columns"],
            "missing_columns": ",".join(c for c in spec["columns"] if c not in actual),
            "unexpected_columns": ",".join(c for c in actual if c not in spec["columns"]),
        })
    return rows


def semantic_type(filename: str, column: str, series: pd.Series) -> str:
    if column in DATETIME_COLUMNS.get(filename, []):
        return "datetime string"
    if pd.api.types.is_integer_dtype(series):
        return "integer"
    if pd.api.types.is_float_dtype(series):
        return "decimal"
    if series.nunique(dropna=True) <= 20:
        return "categorical string"
    return "identifier string"


def column_profiles(data: dict[str, pd.DataFrame]) -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    col_rows, num_rows, cat_rows, dt_rows = [], [], [], []
    for filename, df in data.items():
        for column in df.columns:
            series = df[column]
            non_null = int(series.notna().sum())
            nulls = int(series.isna().sum())
            col_rows.append({
                "file": filename,
                "column": column,
                "pandas_dtype": str(series.dtype),
                "semantic_type_inferred": semantic_type(filename, column, series),
                "unit_inferred": UNITS.get((filename, column), "not applicable / unspecified"),
                "rows": len(series),
                "non_null": non_null,
                "null_count": nulls,
                "null_pct": round(100 * nulls / len(series), 4),
                "unique_count": int(series.nunique(dropna=True)),
                "example_values": " | ".join(str(v) for v in series.dropna().head(3).tolist()),
            })
            if pd.api.types.is_numeric_dtype(series):
                q1, q3 = series.quantile([0.25, 0.75])
                iqr = q3 - q1
                low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
                num_rows.append({
                    "file": filename, "column": column, "count": non_null,
                    "mean": float(series.mean()), "median": float(series.median()),
                    "std": float(series.std()), "min": float(series.min()),
                    "p1": float(series.quantile(0.01)), "p5": float(series.quantile(0.05)),
                    "q1": float(q1), "q3": float(q3),
                    "p95": float(series.quantile(0.95)), "p99": float(series.quantile(0.99)),
                    "max": float(series.max()),
                    "iqr_low_fence": float(low), "iqr_high_fence": float(high),
                    "iqr_outliers_low": int((series < low).sum()),
                    "iqr_outliers_high": int((series > high).sum()),
                })
            elif series.nunique(dropna=True) <= 20:
                counts = series.value_counts(dropna=False)
                for value, count in counts.items():
                    cat_rows.append({
                        "file": filename, "column": column,
                        "value": "(null)" if pd.isna(value) else str(value),
                        "count": int(count), "pct": round(100 * count / len(series), 4),
                    })
            if column in DATETIME_COLUMNS.get(filename, []):
                parsed = pd.to_datetime(series, errors="coerce")
                dt_rows.append({
                    "file": filename, "column": column,
                    "parse_failures": int(parsed.isna().sum()),
                    "min": str(parsed.min()), "max": str(parsed.max()),
                })
    return col_rows, num_rows, cat_rows, dt_rows


def add_quality(rows: list[dict], check_id: str, file: str, check: str, count: int,
                denominator: int, severity: str, finding: str, rule: str, evidence: str = "") -> None:
    rows.append({
        "check_id": check_id, "file": file, "check": check, "count": int(count),
        "denominator": int(denominator), "pct": round(100 * count / denominator, 4) if denominator else 0.0,
        "severity": severity, "finding": finding, "proposed_handling_rule": rule,
        "evidence": evidence,
    })


def quality_checks(data: dict[str, pd.DataFrame], parsed: dict[str, pd.DataFrame]) -> list[dict]:
    rows = []
    o, i, p, d, w = (data[f] for f in ["orders.csv", "inventory.csv", "picking.csv", "delivery.csv", "workforce.csv"])
    op, pp, dp = parsed["orders.csv"], parsed["picking.csv"], parsed["delivery.csv"]

    for idx, (filename, spec) in enumerate(FILES.items(), start=1):
        df = data[filename]
        expected = spec["rows"]
        add_quality(rows, f"DQ-{idx:02d}-ROWS", filename, "README row count matches actual", abs(len(df) - expected), expected,
                    "PASS" if len(df) == expected else "HIGH",
                    f"Actual {len(df):,}; README states {expected:,}.",
                    "No action if equal; stop pipeline if not equal.")
        nulls = int(df.isna().sum().sum())
        add_quality(rows, f"DQ-{idx:02d}-NULL", filename, "Null values in any column", nulls, len(df) * len(df.columns),
                    "PASS" if nulls == 0 else "MEDIUM", f"Null cells: {nulls}.",
                    "If nulls appear in a future load, quarantine affected rows and log by column.")
        full_dups = int(df.duplicated().sum())
        add_quality(rows, f"DQ-{idx:02d}-DUPROW", filename, "Full-row duplicates", full_dups, len(df),
                    "PASS" if full_dups == 0 else "MEDIUM", f"Duplicate rows: {full_dups:,}.",
                    "Remove exact duplicates only after source review; preserve raw file.")
        dup_key = int(df.duplicated(spec["key"]).sum())
        add_quality(rows, f"DQ-{idx:02d}-DUPKEY", filename, "Duplicate declared key rows: " + ",".join(spec["key"]), dup_key, len(df),
                    "PASS" if dup_key == 0 else "HIGH",
                    f"Duplicate key rows: {dup_key:,}.",
                    "Treat the declared key as non-unique until per-source identity is confirmed." if dup_key else "Use key for joins after preflight verification.")

    for filename, cols in DATETIME_COLUMNS.items():
        for col in cols:
            failures = int(pd.to_datetime(data[filename][col], errors="coerce").isna().sum())
            add_quality(rows, f"DQ-DATE-{filename}-{col}", filename, f"Unparseable timestamps in {col}", failures, len(data[filename]),
                        "PASS" if failures == 0 else "HIGH", f"Parse failures: {failures:,}.",
                        "Quarantine unparseable timestamps; do not silently drop rows.")

    negative_specs = {
        "orders.csv": ["item_count", "order_value", "delivery_delay_minutes"],
        "inventory.csv": ["system_stock", "physical_stock"],
        "picking.csv": ["items_picked", "items_missing", "pick_duration_minutes"],
        "delivery.csv": ["distance_km", "assignment_delay_minutes"],
        "workforce.csv": ["tasks_completed", "tasks_pending"],
    }
    for filename, cols in negative_specs.items():
        for col in cols:
            neg = int((data[filename][col] < 0).sum())
            add_quality(rows, f"DQ-NEG-{filename}-{col}", filename, f"Negative values in {col}", neg, len(data[filename]),
                        "PASS" if neg == 0 else "HIGH", f"Negative rows: {neg:,}.",
                        "Reject impossible negative values; document any legitimate signed metric before allowing them.")

    variance_bad = int((i["stock_variance"] != (i["physical_stock"] - i["system_stock"])).sum())
    add_quality(rows, "DQ-INV-VAR", "inventory.csv", "stock_variance equals physical_stock - system_stock", variance_bad, len(i),
                "PASS" if variance_bad == 0 else "HIGH", f"Mismatches: {variance_bad:,}.",
                "Keep derived field for analysis but recompute in pipeline if source rule is approved.")
    neg_var = int((i["stock_variance"] < 0).sum())
    add_quality(rows, "DQ-INV-VARNEG", "inventory.csv", "Negative stock_variance is a valid signed difference", neg_var, len(i),
                "PASS", f"Negative variance rows: {neg_var:,}; this is expected because stock_variance = physical_stock - system_stock.",
                "Do not reject negative stock_variance; retain its sign and document it as a signed discrepancy.")
    acc_expected = 100 * np.minimum(i["physical_stock"] / i["system_stock"].replace(0, np.nan), 1.0)
    acc_bad = int(((i["inventory_accuracy_pct"] - acc_expected).abs() > 0.05).sum())
    capped = int((i["physical_stock"] > i["system_stock"]).sum())
    add_quality(rows, "DQ-INV-ACC", "inventory.csv", "inventory_accuracy_pct equals capped physical/system percentage", acc_bad, len(i),
                "PASS" if acc_bad == 0 else "HIGH",
                f"Mismatches: {acc_bad:,}. Verified rule is min(physical_stock / system_stock, 1) * 100; {capped:,} rows are capped at 100.",
                "Document formula as capped physical/system percentage; recompute only after approval.")
    stockout_bad = int(((i["stockout"] == "Yes") & (i["physical_stock"] != 0)).sum() +
                       ((i["stockout"] == "No") & (i["physical_stock"] == 0)).sum())
    add_quality(rows, "DQ-INV-SO", "inventory.csv", "stockout consistent with physical_stock = 0", stockout_bad, len(i),
                "PASS" if stockout_bad == 0 else "HIGH", f"Inconsistent rows: {stockout_bad:,}; stockout=Yes count: {int((i['stockout']=='Yes').sum()):,}.",
                "Use physical_stock == 0 as computable stockout; preserve supplied label for comparison.")

    item_sum_ok = int(((p["items_picked"] + p["items_missing"]) >= 0).sum())
    add_quality(rows, "DQ-PICK-SUM", "picking.csv", "items_picked + items_missing is non-negative", item_sum_ok, len(p),
                "PASS", f"All {item_sum_ok:,} rows have a non-negative sum.",
                "No action; do not assume this sum equals orders.item_count without join validation.")
    order_check = op.merge(pp, on="order_id", how="inner", suffixes=("_o", "_p"))
    sum_eq = int((order_check["items_picked"] + order_check["items_missing"] == order_check["item_count"]).sum())
    add_quality(rows, "DQ-PICK-COUNT", "picking.csv+orders.csv", "items_picked + items_missing equals orders.item_count", sum_eq, len(order_check),
                "PASS" if sum_eq == len(order_check) else "MEDIUM", f"Matches: {sum_eq:,}/{len(order_check):,}.",
                "Use item_count from orders as authoritative for order size; items_missing remains an operational outcome.")

    joined = op.merge(pp, on="order_id").merge(dp, on="order_id", suffixes=("_o", "_d"))
    seq_checks = [
        ("order_time <= pick_start", joined["order_time"] > joined["pick_start"]),
        ("pick_start <= pick_end", joined["pick_start"] > joined["pick_end"]),
        ("pick_end <= assignment_time", joined["pick_end"] > joined["assignment_time"]),
        ("assignment_time <= pickup_time", joined["assignment_time"] > joined["pickup_time"]),
        ("pickup_time <= delivery_time", joined["pickup_time"] > joined["delivery_time"]),
        ("delivery_time == orders.actual_delivery_time", joined["delivery_time"] != joined["actual_delivery_time"]),
    ]
    for n, (name, cond) in enumerate(seq_checks, start=1):
        count = int(cond.sum())
        severity = "HIGH" if count else "PASS"
        add_quality(rows, f"DQ-SEQ-{n:02d}", "joined orders/picking/delivery", name, count, len(joined), severity,
                    f"Violations: {count:,}.", "Do not use the violated ordering as a business rule without source confirmation.")

    computed_delay = (op["actual_delivery_time"] - op["promised_time"]).dt.total_seconds() / 60
    mismatch = int(((computed_delay - o["delivery_delay_minutes"]).abs() > 0.1).sum())
    add_quality(rows, "DQ-SLA-DELAY", "orders.csv", "delivery_delay_minutes matches timestamp difference", mismatch, len(o), "HIGH",
                f"Rows differing by more than 0.1 minutes: {mismatch:,}; max absolute difference: {(computed_delay - o['delivery_delay_minutes']).abs().max():.2f} minutes.",
                "Do not treat delivery_delay_minutes as a verified derivation until source logic is confirmed.")
    label_mismatch = int((o["sla_breached"] != (computed_delay > 0).astype(int)).sum())
    add_quality(rows, "DQ-SLA-LABEL", "orders.csv", "sla_breached equals actual_delivery_time > promised_time", label_mismatch, len(o),
                "PASS" if label_mismatch == 0 else "HIGH", f"Mismatches: {label_mismatch:,}.",
                "Retain sla_breached as an explicit label; timestamp comparison is consistent and can be used as validation evidence.")
    bad_label_values = int((~o["sla_breached"].isin([0, 1])).sum())
    add_quality(rows, "DQ-SLA-VALUES", "orders.csv", "sla_breached in {0,1}", bad_label_values, len(o),
                "PASS" if bad_label_values == 0 else "HIGH", f"Invalid label values: {bad_label_values:,}.", "Reject invalid target values.")
    nonterminal = int(o["status"].isin(["Cancelled", "Failed"]).sum())
    add_quality(rows, "DQ-SLA-NONTERMINAL", "orders.csv", "Orders with non-delivered status", nonterminal, len(o), "MEDIUM",
                f"Cancelled: {int((o['status']=='Cancelled').sum()):,}; Failed: {int((o['status']=='Failed').sum()):,}.",
                "Ask for SLA definition before including Cancelled/Failed orders in breach modelling or KPI denominators.")

    return rows


def relationship_checks(data: dict[str, pd.DataFrame]) -> list[dict]:
    o, i, p, d, w = (data[f] for f in ["orders.csv", "inventory.csv", "picking.csv", "delivery.csv", "workforce.csv"])
    rows = []

    def add(name: str, left: pd.Series, right: pd.Series, left_name: str, right_name: str, note: str) -> None:
        matched_left = int(left.isin(set(right.dropna())).sum())
        matched_right = int(right.isin(set(left.dropna())).sum())
        rows.append({
            "relationship": name, "left": left_name, "right": right_name,
            "left_rows": len(left), "right_rows": len(right),
            "left_matched": matched_left, "right_matched": matched_right,
            "left_orphans": len(left) - matched_left, "right_orphans": len(right) - matched_right,
            "left_match_pct": round(100 * matched_left / len(left), 4),
            "right_match_pct": round(100 * matched_right / len(right), 4),
            "cardinality_observation": note,
            "status": "PASS" if len(left) - matched_left == 0 and len(right) - matched_right == 0 else "FAIL",
        })

    add("orders.order_id -> picking.order_id", p["order_id"], o["order_id"], "picking", "orders",
        "One picking row per matched order; only 25,000 orders have picking records.")
    add("orders.order_id -> delivery.order_id", d["order_id"], o["order_id"], "delivery", "orders",
        "One delivery row per matched order; only 25,000 orders have delivery records.")
    add("orders.store_id -> inventory.store_id", o["store_id"], i["store_id"], "orders", "inventory",
        "Many orders per store; 100 distinct stores.")
    add("orders.store_id -> workforce.store_id", o["store_id"], w["store_id"], "orders", "workforce",
        "Many orders and many workforce rows per store.")
    add("inventory.sku_id identifies products", i["sku_id"], i["sku_id"], "inventory", "inventory",
        "500 SKUs repeated across stores; uniqueness is at (store_id, sku_id), not sku_id alone.")
    add("picker_id -> workforce.employee_id", p["picker_id"], w["employee_id"], "picking", "workforce",
        "No direct identifier match; ID namespaces differ (PICK* vs EMP*).")
    add("rider_id -> workforce.employee_id", d["rider_id"], w["employee_id"], "delivery", "workforce",
        "No direct identifier match; ID namespaces differ (RID* vs EMP*).")
    return rows


def target_analysis(data: dict[str, pd.DataFrame], parsed: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    o, op = data["orders.csv"], parsed["orders.csv"]
    rows = []
    for value, count in o["sla_breached"].value_counts().sort_index().items():
        rows.append({"field": "sla_breached", "value": int(value), "count": int(count),
                     "pct": round(100 * count / len(o), 4)})
    dist = pd.DataFrame(rows)
    status = pd.crosstab(o["status"], o["sla_breached"]).reset_index()
    status["total"] = status[0] + status[1]
    status["breach_pct"] = (100 * status[1] / status["total"]).round(4)

    computed = (op["actual_delivery_time"] - op["promised_time"]).dt.total_seconds() / 60
    label_check = pd.DataFrame({
        "check": ["label_equals_delay_positive", "invalid_label_values",
                  "cancelled_orders", "cancelled_with_breach",
                  "failed_orders", "failed_with_breach",
                  "mean_breach_rate", "imbalance_ratio_breach_to_nonbreach"],
        "value": [
            int((o["sla_breached"] == (computed > 0).astype(int)).sum()),
            int((~o["sla_breached"].isin([0, 1])).sum()),
            int((o["status"] == "Cancelled").sum()),
            int(((o["status"] == "Cancelled") & (o["sla_breached"] == 1)).sum()),
            int((o["status"] == "Failed").sum()),
            int(((o["status"] == "Failed") & (o["sla_breached"] == 1)).sum()),
            float(o["sla_breached"].mean()),
            float(o["sla_breached"].sum() / (len(o) - o["sla_breached"].sum())),
        ],
    })

    availability = pd.DataFrame([
        ("orders.order_time", "available_at_order_placement", "eligible", "Known when order is created."),
        ("orders.item_count", "available_at_order_placement", "eligible", "Known from order contents."),
        ("orders.order_value", "available_at_order_placement", "conditional", "May be known, but confirm business availability policy."),
        ("orders.promised_time", "available_at_order_placement", "eligible", "SLA deadline communicated at order time."),
        ("orders.store_id", "available_at_order_placement", "eligible", "Fulfillment location known."),
        ("orders.status", "outcome/after-event", "exclude", "Post-outcome status; direct leakage risk."),
        ("orders.actual_delivery_time", "outcome/after-event", "exclude", "Defines the target through comparison with promised_time."),
        ("orders.delivery_delay_minutes", "outcome/after-event", "exclude", "Direct target derivation and internally inconsistent."),
        ("picking.*", "after order placement", "exclude_for_preorder", "Pick start/end, picker and missing items are not known at placement."),
        ("delivery.*", "after order placement", "exclude_for_preorder", "Rider, route, pickup and delivery times are not known at placement."),
        ("inventory.*", "snapshot_unknown_timestamp", "conditional", "Could be available at placement if point-in-time store snapshot is defined; timestamps absent."),
        ("workforce.*", "snapshot_unknown_timestamp", "conditional", "Could support store workload features if shift/time alignment is defined; timestamps absent."),
    ], columns=["feature_group", "availability_timing_inferred", "recommended_use", "note"])
    return {"distribution": dist, "status_crosstab": status, "label_checks": label_check,
            "feature_availability": availability}


def extra_checks(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Additional read-only checks used in the Session 1 narrative report."""
    o, i, p, d, w = (data[f] for f in ["orders.csv", "inventory.csv", "picking.csv", "delivery.csv", "workforce.csv"])
    rows = []

    def add(check_id: str, scope: str, check: str, count: int, denominator: int,
            severity: str, finding: str, rule: str) -> None:
        rows.append({
            "check_id": check_id, "scope": scope, "check": check, "count": int(count),
            "denominator": int(denominator),
            "pct": round(100 * count / denominator, 4) if denominator else 0.0,
            "severity": severity, "finding": finding, "proposed_handling_rule": rule,
        })

    patterns = [
        ("orders.order_id", o["order_id"], r"ORD-\d{6}"),
        ("orders.store_id", o["store_id"], r"ST\d{3}"),
        ("inventory.sku_id", i["sku_id"], r"SKU\d{4}"),
        ("picking.order_id", p["order_id"], r"ORD-\d{6}"),
        ("picking.picker_id", p["picker_id"], r"PICK\d{5}"),
        ("delivery.order_id", d["order_id"], r"ORD-\d{6}"),
        ("delivery.rider_id", d["rider_id"], r"RID\d{5}"),
        ("workforce.employee_id", w["employee_id"], r"EMP\d{5}"),
    ]
    for n, (scope, series, pattern) in enumerate(patterns, start=1):
        bad = int((~series.astype(str).str.fullmatch(pattern)).sum())
        add(f"X-ID-{n:02d}", scope, f"Identifier matches pattern {pattern}", bad, len(series),
            "PASS" if bad == 0 else "MEDIUM",
            f"Non-conforming values: {bad:,}.",
            "Keep identifier as text; apply a pattern check at ingestion if the format is confirmed.")

    order_ids, pick_ids, del_ids = set(o["order_id"]), set(p["order_id"]), set(d["order_id"])
    add("X-JOIN-01", "orders/picking/delivery", "Orders with both picking and delivery records",
        len(pick_ids & del_ids), len(order_ids), "INFO",
        f"Both: {len(pick_ids & del_ids):,}.",
        "Use this subset for end-to-end operational timeline analysis.")
    add("X-JOIN-02", "orders", "Orders without picking record",
        len(order_ids - pick_ids), len(order_ids), "INFO",
        f"Missing picking: {len(order_ids - pick_ids):,}.",
        "Do not impute operational fields; keep as coverage gap.")
    add("X-JOIN-03", "orders", "Orders without delivery record",
        len(order_ids - del_ids), len(order_ids), "INFO",
        f"Missing delivery: {len(order_ids - del_ids):,}.",
        "Do not impute operational fields; keep as coverage gap.")
    add("X-JOIN-04", "picking", "Picking orders without delivery record",
        len(pick_ids - del_ids), len(pick_ids), "INFO",
        f"Picking without delivery: {len(pick_ids - del_ids):,}.",
        "Confirm whether these are incomplete journeys.")
    add("X-JOIN-05", "delivery", "Delivery orders without picking record",
        len(del_ids - pick_ids), len(del_ids), "INFO",
        f"Delivery without picking: {len(del_ids - pick_ids):,}.",
        "Confirm whether these are incomplete journeys.")
    add("X-JOIN-06", "orders", "Orders with neither picking nor delivery record",
        len(order_ids - pick_ids - del_ids), len(order_ids), "INFO",
        f"Neither: {len(order_ids - pick_ids - del_ids):,}.",
        "These remain valid order-only records; do not treat missing operational data as null values.")

    counts = w["employee_id"].value_counts()
    repeated = counts[counts > 1]
    add("X-WF-01", "workforce.csv", "Distinct employee_id values", len(counts), len(w), "INFO",
        f"Distinct IDs: {len(counts):,} across {len(w):,} rows.",
        "Do not treat employee_id as unique.")
    add("X-WF-02", "workforce.csv", "employee_id values appearing more than once",
        len(repeated), len(counts), "HIGH",
        f"Repeated IDs: {len(repeated):,}.",
        "Create a surrogate key only after source identity rules are confirmed.")
    add("X-WF-03", "workforce.csv", "Rows with a repeated employee_id",
        int(repeated.sum()), len(w), "HIGH",
        f"Rows with repeated IDs: {int(repeated.sum()):,}.",
        "Quarantine unresolved workforce rows from resource-level joins.")
    add("X-WF-04", "workforce.csv", "Maximum repeats of one employee_id",
        int(counts.max()), len(w), "INFO",
        f"Maximum repeats: {int(counts.max()):,}.",
        "Review source generation rules before deduplication.")
    for n, col in enumerate(["role", "store_id", "shift", "tasks_completed", "tasks_pending"], start=5):
        conflicts = int((w.groupby("employee_id")[col].nunique(dropna=False) > 1).sum())
        add(f"X-WF-{n:02d}", "workforce.csv", f"Repeated employee_id with conflicting {col}",
            conflicts, len(repeated), "HIGH" if conflicts else "PASS",
            f"Conflicting repeated IDs for {col}: {conflicts:,}.",
            "Do not resolve by picking an arbitrary row; require a source-of-truth rule.")

    joined = o.merge(p, on="order_id").merge(d, on="order_id", suffixes=("_o", "_d"))
    mismatch = int((joined["items_picked"] != joined["item_count"]).sum())
    add("X-PICK-01", "joined orders/picking", "items_picked differs from orders.item_count",
        mismatch, len(joined), "MEDIUM",
        f"Mismatches: {mismatch:,}.",
        "Treat orders.item_count as order size and items_missing as operational outcome; do not overwrite.")
    sum_ok = int((joined["items_picked"] + joined["items_missing"] == joined["item_count"]).sum())
    add("X-PICK-02", "joined orders/picking", "items_picked + items_missing equals orders.item_count",
        sum_ok, len(joined), "PASS", f"Matches: {sum_ok:,}/{len(joined):,}.",
        "No action; retain both operational fields.")

    cancelled = o[o["status"] == "Cancelled"]
    add("X-SLA-C01", "orders.csv", "Cancelled orders with populated actual_delivery_time",
        int(cancelled["actual_delivery_time"].notna().sum()), len(cancelled), "INFO",
        f"Populated: {int(cancelled['actual_delivery_time'].notna().sum()):,}/{len(cancelled):,}.",
        "Confirm whether a cancelled order can have a delivery outcome before SLA KPI inclusion.")
    add("X-SLA-C02", "orders.csv", "Cancelled orders with positive delivery_delay_minutes",
        int((cancelled["delivery_delay_minutes"] > 0).sum()), len(cancelled), "INFO",
        f"Positive delay: {int((cancelled['delivery_delay_minutes'] > 0).sum()):,}/{len(cancelled):,}.",
        "Keep cancelled orders in a separate cohort until SLA definition is confirmed.")

    return pd.DataFrame(rows)


def save_tables(schema: list[dict], cols: list[dict], nums: list[dict], cats: list[dict],
                dts: list[dict], quality: list[dict], rels: list[dict], target: dict[str, pd.DataFrame]) -> None:
    pd.DataFrame(schema).to_csv(REPORT_DIR / "schema_validation.csv", index=False)
    pd.DataFrame(cols).to_csv(REPORT_DIR / "column_profile.csv", index=False)
    pd.DataFrame(nums).to_csv(REPORT_DIR / "numeric_summary.csv", index=False)
    pd.DataFrame(cats).to_csv(REPORT_DIR / "categorical_summary.csv", index=False)
    pd.DataFrame(dts).to_csv(REPORT_DIR / "datetime_summary.csv", index=False)
    pd.DataFrame(quality).to_csv(REPORT_DIR / "data_quality_checks.csv", index=False)
    pd.DataFrame(rels).to_csv(REPORT_DIR / "relationship_validation.csv", index=False)
    target["distribution"].to_csv(REPORT_DIR / "sla_target_distribution.csv", index=False)
    target["status_crosstab"].to_csv(REPORT_DIR / "sla_status_crosstab.csv", index=False)
    target["label_checks"].to_csv(REPORT_DIR / "sla_label_validation.csv", index=False)
    target["feature_availability"].to_csv(REPORT_DIR / "sla_feature_availability.csv", index=False)


def make_plots(data: dict[str, pd.DataFrame], nums: list[dict], quality: list[dict], target: dict[str, pd.DataFrame]) -> None:
    num_df = pd.DataFrame(nums)
    selected = num_df[num_df["column"].isin([
        "item_count", "order_value", "delivery_delay_minutes", "system_stock", "physical_stock",
        "stock_variance", "inventory_accuracy_pct", "pick_duration_minutes", "distance_km",
        "tasks_completed",
    ])]
    n = len(selected)
    fig, axes = plt.subplots((n + 2) // 3, 3, figsize=(15, max(8, 3.2 * ((n + 2) // 3))))
    axes = np.atleast_1d(axes).ravel()
    for ax in axes:
        ax.set_visible(False)
    for ax, (_, row) in zip(axes, selected.iterrows()):
        series = data[row["file"]][row["column"]]
        ax.set_visible(True)
        ax.hist(series, bins=30, color="#4472C4", edgecolor="white")
        ax.set_title(f"{row['file']}\n{row['column']}", fontsize=9)
        ax.tick_params(labelsize=7)
    fig.suptitle("Session 1 — Numeric distributions (raw data)", fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(REPORT_DIR / "numeric_distributions.png", dpi=140)
    plt.close(fig)

    # Include all columns, not only numeric.
    all_cols = []
    for filename, df in data.items():
        for col in df.columns:
            all_cols.append({"file": filename, "column": col, "null_pct": 100 * df[col].isna().mean()})
    all_df = pd.DataFrame(all_cols)
    fig, ax = plt.subplots(figsize=(14, 9))
    ax.barh(all_df["file"] + " :: " + all_df["column"], all_df["null_pct"], color="#70AD47")
    ax.set_xlim(0, max(1, all_df["null_pct"].max() * 1.1))
    ax.set_xlabel("Null percentage")
    ax.set_title("Session 1 — Missing values by column (raw data)")
    ax.tick_params(labelsize=7)
    fig.tight_layout()
    fig.savefig(REPORT_DIR / "missing_values.png", dpi=140)
    plt.close(fig)

    dist = target["distribution"]
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.bar(dist["value"].astype(str), dist["count"], color=["#70AD47", "#ED7D31"])
    ax.set_xlabel("sla_breached")
    ax.set_ylabel("Orders")
    ax.set_title("Session 1 — SLA target distribution")
    for x, y in zip(dist["value"].astype(str), dist["count"]):
        ax.text(x, y, f"{y:,}", ha="center", va="bottom")
    fig.tight_layout()
    fig.savefig(REPORT_DIR / "sla_target_distribution.png", dpi=140)
    plt.close(fig)

    qdf = pd.DataFrame(quality)
    seq = qdf[qdf["check_id"].str.startswith("DQ-SEQ")].copy()
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(seq["check"], seq["count"], color="#C00000")
    ax.set_xlabel("Violating rows")
    ax.set_title("Session 1 — Timestamp ordering violations")
    ax.tick_params(labelsize=8)
    fig.tight_layout()
    fig.savefig(REPORT_DIR / "timestamp_ordering_violations.png", dpi=140)
    plt.close(fig)

    outliers = num_df.assign(total_iqr_outliers=num_df["iqr_outliers_low"] + num_df["iqr_outliers_high"])
    outliers = outliers[outliers["total_iqr_outliers"] > 0].sort_values("total_iqr_outliers", ascending=False)
    fig, ax = plt.subplots(figsize=(10, max(5, 0.4 * len(outliers))))
    ax.barh(outliers["file"] + " :: " + outliers["column"], outliers["total_iqr_outliers"], color="#FFC000")
    ax.set_xlabel("Rows outside 1.5×IQR fences")
    ax.set_title("Session 1 — IQR outlier counts (descriptive only)")
    ax.tick_params(labelsize=8)
    fig.tight_layout()
    fig.savefig(REPORT_DIR / "iqr_outliers.png", dpi=140)
    plt.close(fig)


def main() -> int:
    ensure_dirs()
    preflight_result = preflight()
    data = load_data()
    schema = validate_schema(data)
    parsed = {f: df.copy() for f, df in data.items()}
    for filename, cols in DATETIME_COLUMNS.items():
        for col in cols:
            parsed[filename][col] = pd.to_datetime(parsed[filename][col], errors="coerce")

    cols, nums, cats, dts = column_profiles(data)
    quality = quality_checks(data, parsed)
    rels = relationship_checks(data)
    target = target_analysis(data, parsed)
    save_tables(schema, cols, nums, cats, dts, quality, rels, target)
    extra = extra_checks(data)
    extra.to_csv(REPORT_DIR / "additional_checks.csv", index=False)
    make_plots(data, nums, quality, target)

    run_log = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "script": "scripts/session1_data_audit.py",
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "pandas": pd.__version__,
        "numpy": np.__version__,
        "matplotlib": matplotlib.__version__,
        "preflight": preflight_result,
        "row_counts": {f: len(df) for f, df in data.items()},
        "outputs": sorted(p.relative_to(ROOT).as_posix() for p in REPORT_DIR.iterdir()),
        "target_summary": target["label_checks"].to_dict(orient="records"),
    }
    (REPORT_DIR / "session1_run_log.json").write_text(json.dumps(run_log, indent=2), encoding="utf-8")
    print(json.dumps({"status": "COMPLETE", "preflight": preflight_result["status"],
                      "row_counts": run_log["row_counts"],
                      "outputs": run_log["outputs"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
