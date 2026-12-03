"""Validate the original raw files without modifying them."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from macroops.constants import DATA_CLASSIFICATION, STAGE_NAME  # noqa: E402
from macroops.data.preflight import run_preflight  # noqa: E402
from macroops.logging import write_json, write_text  # noqa: E402
from macroops.paths import ProjectPaths  # noqa: E402


def render_report(report: dict) -> str:
    checksums = report["checksums"]
    summary = report["summary"]
    lines = [
        f"# Stage 1 Raw Preflight — {report['status']}",
        "",
        f"- Stage: {report['stage']}",
        f"- Generated (UTC): {report['generated_at_utc']}",
        f"- Data classification: {report['data_classification']}",
        f"- Raw directory: `{report['raw_dir']}`",
        f"- Manifest: `{report['manifest_path']}`",
        "",
        "## Checksum verification",
        "",
        f"- Manifest entries: {checksums['manifest_entries']}",
        f"- Actual files: {checksums['actual_files']}",
        f"- Missing files: {checksums['missing_files'] or 'none'}",
        f"- Unexpected files: {checksums['unexpected_files'] or 'none'}",
        f"- All checksums match: {checksums['all_match']}",
        "",
        "| File | Match | SHA-256 |",
        "| --- | --- | --- |",
    ]
    for name, detail in checksums["files"].items():
        lines.append(f"| `{name}` | {detail['match']} | `{detail['actual_sha256']}` |")

    lines.extend(
        [
            "",
            "## Schema and value checks",
            "",
            "| Dataset | Status | Rows | Columns | Empty cells | Full-row duplicates | Identifier violations | Timestamp parse failures |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for dataset, detail in report["files"].items():
        schema = detail["schema"]
        lines.append(
            f"| `{dataset}` | {detail['status']} | {schema['actual_rows']:,} | "
            f"{len(schema['actual_columns'])} | {schema['empty_cells']} | "
            f"{detail['full_row_duplicates']} | {detail['identifier_violation_total']} | "
            f"{detail['datetime_parse_failure_total']} |"
        )

    lines.extend(
        [
            "",
            "## Summary",
            "",
            f"- Overall preflight status: **{report['status']}**",
            f"- Total empty cells: {summary['total_empty_cells']}",
            f"- Total full-row duplicates: {summary['total_full_row_duplicates']}",
            f"- Total identifier violations: {summary['total_identifier_violations']}",
            f"- Total timestamp parse failures: {summary['total_datetime_parse_failures']}",
            "",
            f"All data remains {DATA_CLASSIFICATION}. This check is read-only; "
            f"no raw file was modified. Scope: {STAGE_NAME}.",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    paths = ProjectPaths.from_config(ROOT)
    paths.ensure_output_dirs()
    report, _ = run_preflight(paths)

    write_json(paths.reports_stage1_dir / "raw_preflight.json", report)
    write_text(
        paths.reports_stage1_dir / "raw_preflight.md",
        render_report(report),
    )

    print(f"PREFLIGHT_{report['status']}")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
