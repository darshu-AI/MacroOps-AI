"""Build Stage 1 curated copies, flags, lineage and SQLite analytical tables."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from macroops.constants import (  # noqa: E402
    DATA_CLASSIFICATION,
    EXPECTED_ROWS,
    SNAPSHOT_TIMING_STATUS,
    STAGE1_RULE_IDS,
    STAGE_NAME,
    UNRESOLVED_BUSINESS_RULES,
)
from macroops.data.coverage import (  # noqa: E402
    contradiction_resolution,
    delay_summary,
    inventory_accuracy_summary,
    operational_timeline_summary,
    order_coverage_summary,
    order_id_sets,
    sla_status_summary,
    workforce_identity_summary,
)
from macroops.data.curation import (  # noqa: E402
    build_curated_frames,
    build_curated_summary,
    write_sqlite,
)
from macroops.data.preflight import run_preflight, verify_checksums, sha256_file  # noqa: E402
from macroops.data.relationships import validate_relationships  # noqa: E402
from macroops.logging import utc_now_iso, write_json, write_text  # noqa: E402
from macroops.paths import ProjectPaths  # noqa: E402


RULE_DESCRIPTIONS = {
    "C-01": "Original raw files were never written; curated copies go to Datasets/processed/.",
    "C-02": "Checksum, schema, row-count, null, identifier and timestamp gates were run before curation.",
    "C-03": "Parsed timestamp columns were appended; raw timestamp strings were retained unchanged.",
    "C-04": "Workforce employee_id was not deduplicated; repeated IDs are flagged only.",
    "C-05": "No picker/rider to employee join was materialised; direct-match flags record zero matches.",
    "C-06": "Operational coverage is flagged; no picking/delivery rows were imputed.",
    "C-07": "delivery.csv.delivery_time remains separate from orders.actual_delivery_time.",
    "C-08": "Timestamp-derived delay and difference columns are appended; supplied delay is unchanged.",
    "C-09": "Cancelled/Failed orders are segmented as unresolved; no SLA rule was assumed.",
    "C-10": "The supplied sla_breached label is preserved without relabelling.",
    "C-11": "Inventory formulas are validated in appended columns; accuracy is checked at supplied one-decimal precision; signed variance is retained.",
    "C-12": "items_picked and items_missing are preserved; item reconciliation is a flag.",
    "C-14": "Categorical labels are preserved without renaming or merging.",
    "C-15": "Every curated row carries a synthetic-data classification value.",
    "C-18": "Source checksums, rule IDs, row counts and output hashes are recorded in the transform log.",
    "C-19": "Inventory/workforce snapshot timing is explicitly marked unknown; no timestamp was invented.",
}


def render_contradictions(payload: dict) -> str:
    lines = [
        "# Stage 1 Audit Contradiction Resolution",
        "",
        "All results below were recomputed directly from the original CSV files. "
        "No Session 1 statement was accepted without direct verification.",
        "",
    ]
    for name, detail in payload["checks"].items():
        lines.append(f"## {name.replace('_', ' ').title()}")
        lines.append("")
        for key, value in detail.items():
            if key == "resolution":
                continue
            lines.append(f"- `{key}`: {value}")
        lines.append("")
        lines.append(f"**Resolution:** {detail['resolution']}")
        lines.append("")
    lines.append(f"Data classification: {DATA_CLASSIFICATION}.")
    return "\n".join(lines)


def main() -> int:
    paths = ProjectPaths.from_config(ROOT)
    paths.ensure_output_dirs()

    preflight, frames = run_preflight(paths)
    if preflight["status"] != "PASS":
        write_json(paths.reports_stage1_dir / "build_blocked.json", preflight)
        print("STAGE1_BUILD_BLOCKED_PREFLIGHT_FAILED")
        return 1

    coverage_sets = order_id_sets(frames)
    curated = build_curated_frames(frames, coverage_sets)
    curated_summary = build_curated_summary(curated, frames)
    relationships = validate_relationships(frames)
    contradictions = contradiction_resolution(frames)

    direct_checks = {
        "coverage": order_coverage_summary(frames),
        "workforce_identity": workforce_identity_summary(frames),
        "operational_timelines": operational_timeline_summary(frames),
        "delivery_delay": delay_summary(frames),
        "inventory_accuracy": inventory_accuracy_summary(frames),
        "sla_status": sla_status_summary(frames),
        "snapshot_timing": {
            "inventory": {
                "rows": len(frames["inventory"]),
                "snapshot_timing_status": SNAPSHOT_TIMING_STATUS,
                "snapshot_timestamp_column_present": False,
            },
            "workforce": {
                "rows": len(frames["workforce"]),
                "snapshot_timing_status": SNAPSHOT_TIMING_STATUS,
                "snapshot_timestamp_column_present": False,
            },
            "resolution": (
                "B-08 is recorded as an explicit data-quality flag in inventory and "
                "workforce curated outputs. No snapshot timestamp was inferred."
            ),
        },
    }

    output_hashes: dict[str, str] = {}
    for dataset, frame in curated.items():
        output_path = paths.curated_path(dataset)
        # Match the original curated byte format on Windows, macOS and Linux.
        frame.to_csv(output_path, index=False, lineterminator="\r\n")
        output_hashes[output_path.name] = sha256_file(output_path)

    post_build_checksums = verify_checksums(paths.raw_dir, paths.manifest_path)

    transform_log = {
        "stage": STAGE_NAME,
        "generated_at_utc": utc_now_iso(),
        "status": "PASS" if post_build_checksums["all_match"] else "FAIL",
        "data_classification": DATA_CLASSIFICATION,
        "approval": {
            "stage1": "Explicitly approved by user",
            "stage2": "Not approved; dashboard, SLA monitoring and exception management not started",
        },
        "source": {
            "raw_dir": paths.report_path(paths.raw_dir),
            "manifest_path": paths.report_path(paths.manifest_path),
            "checksums": preflight["checksums"]["files"],
            "row_counts": EXPECTED_ROWS,
        },
        "outputs": {
            "curated_csv": {
                name: {
                    "path": paths.report_path(paths.curated_path(dataset)),
                    "sha256": digest,
                    "rows": len(curated[dataset]),
                }
                for name, digest in output_hashes.items()
                for dataset in [name.removesuffix("_curated.csv")]
            },
            "analytics_db": paths.report_path(paths.analytics_db),
            "reports_dir": paths.report_path(paths.reports_stage1_dir),
        },
        "rules_applied": [
            {"id": rule_id, "status": "APPLIED", "description": RULE_DESCRIPTIONS[rule_id]}
            for rule_id in STAGE1_RULE_IDS
        ],
        "rules_not_applied": [
            "C-13 outlier capping/removal — not applied; flags only were not added at this stage",
            "C-16 prediction leakage gate — deferred to model work",
            "C-17 synthetic replacement records — prohibited and not created",
        ],
        "unresolved_business_rules": list(UNRESOLVED_BUSINESS_RULES),
        "transformations": [
            "Raw string columns copied unchanged into curated CSV files.",
            "Typed datetime columns appended with _parsed suffix; timezone was not assumed.",
            "Validation flags and provisional status cohorts appended; no SLA label was changed.",
            "Inventory/workforce snapshot timing explicitly marked unknown; no timestamp was invented.",
            "Workbook-ready tables written to SQLite with stage1 quality and lineage tables.",
        ],
        "preflight_status": preflight["status"],
        "post_build_checksum_verification": post_build_checksums,
        "lineage_note": (
            "This log is the authoritative Stage 1 lineage record. Derived artifacts "
            "are synthetic demonstration data and must not be presented as real "
            "company data."
        ),
    }

    write_json(paths.reports_stage1_dir / "transform_log.json", transform_log)
    write_json(paths.reports_stage1_dir / "curated_summary.json", curated_summary)
    write_json(paths.reports_stage1_dir / "relationship_validation.json", relationships)
    write_json(paths.reports_stage1_dir / "direct_checks.json", direct_checks)
    write_json(paths.reports_stage1_dir / "contradiction_resolution.json", contradictions)
    write_text(
        paths.reports_stage1_dir / "contradiction_resolution.md",
        render_contradictions(contradictions),
    )

    write_sqlite(curated, curated_summary, transform_log, paths.analytics_db)

    final_checksums = verify_checksums(paths.raw_dir, paths.manifest_path)
    if not final_checksums["all_match"]:
        transform_log["status"] = "FAIL"
        write_json(paths.reports_stage1_dir / "transform_log.json", transform_log)
        print("STAGE1_BUILD_FAILED_RAW_CHECKSUM_DRIFT")
        return 1

    print("STAGE1_BUILD_COMPLETE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
