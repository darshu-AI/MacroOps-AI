"""Validate Stage 1 curated outputs against the untouched raw files."""

from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from macroops.constants import (  # noqa: E402
    DATA_CLASSIFICATION,
    EXPECTED_COLUMNS,
    EXPECTED_ROWS,
)
from macroops.data.preflight import run_preflight  # noqa: E402
from macroops.data.schema import read_csv_as_text  # noqa: E402
from macroops.logging import utc_now_iso, write_json, write_text  # noqa: E402
from macroops.paths import ProjectPaths  # noqa: E402


def main() -> int:
    paths = ProjectPaths.from_config(ROOT)
    paths.ensure_output_dirs()
    preflight, raw_frames = run_preflight(paths)
    summary_path = paths.reports_stage1_dir / "curated_summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))

    errors: list[str] = []
    results: dict[str, dict] = {}

    if preflight["status"] != "PASS":
        errors.append("Raw preflight failed; curated validation cannot be trusted.")

    for dataset in EXPECTED_COLUMNS:
        curated_path = paths.curated_path(dataset)
        if not curated_path.is_file():
            errors.append(f"Missing curated file: {paths.report_path(curated_path)}")
            continue

        curated = read_csv_as_text(curated_path)
        raw = raw_frames[dataset]
        original_columns = EXPECTED_COLUMNS[dataset]
        added_columns = [c for c in curated.columns if c not in original_columns]
        stored_flags = summary["datasets"][dataset]["quality_flags"]
        recomputed_flags: dict[str, dict[str, int]] = {}
        for column, counts in stored_flags.items():
            values = curated[column].astype(str)
            recomputed_flags[column] = {
                "true": int(values.eq("True").sum()),
                "false": int(values.eq("False").sum()),
            }

        checks = {
            "row_count_matches_raw": len(curated) == len(raw) == EXPECTED_ROWS[dataset],
            "original_columns_in_order": list(curated.columns[: len(original_columns)])
            == original_columns,
            "raw_values_unchanged": curated[original_columns].reset_index(drop=True).equals(
                raw[original_columns].reset_index(drop=True)
            ),
            "no_empty_cells": int(curated.eq("").sum().sum()) == 0,
            "synthetic_label_present": bool(
                curated["data_classification"].eq(DATA_CLASSIFICATION).all()
            ),
            "source_row_number_present": "source_row_number" in curated.columns,
            "quality_flags_match_summary": recomputed_flags == stored_flags,
        }

        if dataset == "orders":
            checks["order_id_unique"] = bool(curated["order_id"].is_unique)
        elif dataset == "picking":
            checks["order_id_unique"] = bool(curated["order_id"].is_unique)
        elif dataset == "delivery":
            checks["order_id_unique"] = bool(curated["order_id"].is_unique)
        elif dataset == "inventory":
            checks["composite_key_unique"] = bool(
                not curated[["store_id", "sku_id"]].duplicated().any()
            )
        elif dataset == "workforce":
            checks["employee_id_not_deduplicated"] = len(curated) == EXPECTED_ROWS[dataset]

        for name, passed in checks.items():
            if not passed:
                errors.append(f"{dataset}: {name} failed")

        results[dataset] = {
            "path": paths.report_path(curated_path),
            "rows": len(curated),
            "original_column_count": len(original_columns),
            "added_column_count": len(added_columns),
            "added_columns": added_columns,
            "checks": checks,
            "status": "PASS" if all(checks.values()) else "FAIL",
        }

    db_path = paths.analytics_db
    db_checks = {
        "exists": db_path.is_file(),
        "non_empty": db_path.is_file() and db_path.stat().st_size > 0,
    }
    for name, passed in db_checks.items():
        if not passed:
            errors.append(f"analytics.sqlite: {name} failed")

    validation = {
        "stage": "Stage 1 curated data validation",
        "generated_at_utc": utc_now_iso(),
        "status": "PASS" if not errors else "FAIL",
        "data_classification": DATA_CLASSIFICATION,
        "raw_checksums_pass": preflight["checksums"]["all_match"],
        "datasets": results,
        "analytics_db": {"path": paths.report_path(db_path), "checks": db_checks},
        "errors": errors,
    }

    write_json(paths.reports_stage1_dir / "curated_validation.json", validation)

    lines = [
        f"# Stage 1 Curated Validation — {validation['status']}",
        "",
        f"- Generated (UTC): {validation['generated_at_utc']}",
        f"- Raw checksums pass: {validation['raw_checksums_pass']}",
        f"- Data classification: {validation['data_classification']}",
        "",
        "| Dataset | Rows | Original columns | Added columns | Status |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for dataset, detail in results.items():
        lines.append(
            f"| `{dataset}` | {detail['rows']:,} | {detail['original_column_count']} | "
            f"{detail['added_column_count']} | {detail['status']} |"
        )
    lines.extend(["", "## Errors", ""])
    lines.extend([f"- {error}" for error in errors] or ["- None"])
    write_text(paths.reports_stage1_dir / "curated_validation.md", "\n".join(lines))

    print(f"CURATED_VALIDATION_{validation['status']}")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
