"""Read-only preflight checks for the original source files."""

import hashlib
from pathlib import Path
from typing import Any

import pandas as pd

from ..constants import DATA_CLASSIFICATION, RAW_CSV_FILES, STAGE_NAME
from ..logging import utc_now_iso
from ..paths import ProjectPaths
from .schema import (
    categorical_violations,
    datetime_parse_failures,
    identifier_pattern_violations,
    read_csv_as_text,
    validate_schema,
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_manifest(path: Path) -> dict[str, str]:
    manifest: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        filename = parts[1].lstrip("*")
        manifest[filename] = parts[0].lower()
    return manifest


def verify_checksums(
    raw_dir: Path, manifest_path: Path
) -> dict[str, Any]:
    expected = load_manifest(manifest_path)
    actual_files = sorted(path.name for path in raw_dir.iterdir() if path.is_file())
    actual = {name: sha256_file(raw_dir / name) for name in actual_files}

    missing = sorted(set(expected) - set(actual))
    unexpected = sorted(set(actual) - set(expected))
    files: dict[str, dict[str, Any]] = {}
    for name in sorted(expected):
        actual_hash = actual.get(name)
        files[name] = {
            "expected_sha256": expected[name],
            "actual_sha256": actual_hash,
            "match": actual_hash == expected[name] if actual_hash else False,
        }

    all_match = not missing and not unexpected and all(
        item["match"] for item in files.values()
    )
    return {
        "manifest_entries": len(expected),
        "actual_files": len(actual),
        "missing_files": missing,
        "unexpected_files": unexpected,
        "all_match": all_match,
        "files": files,
    }


def run_preflight(paths: ProjectPaths) -> tuple[dict[str, Any], dict[str, pd.DataFrame]]:
    """Validate raw files and return a JSON-safe report plus raw frames."""
    checksums = verify_checksums(paths.raw_dir, paths.manifest_path)
    frames: dict[str, pd.DataFrame] = {}
    file_results: dict[str, dict[str, Any]] = {}

    for dataset in RAW_CSV_FILES:
        path = paths.raw_path(dataset)
        frame = read_csv_as_text(path)
        frames[dataset] = frame

        schema = validate_schema(frame, dataset)
        identifiers = identifier_pattern_violations(frame, dataset)
        categories = categorical_violations(frame, dataset)
        datetimes = datetime_parse_failures(frame, dataset)

        identifier_total = sum(
            item["violation_count"] for item in identifiers.values()
        )
        categorical_total = sum(
            item["violation_count"] for item in categories.values()
        )
        datetime_total = sum(
            item["parse_failure_count"] for item in datetimes.values()
        )
        full_row_duplicates = int(frame.duplicated().sum())

        passed = (
            schema["status"] == "PASS"
            and identifier_total == 0
            and categorical_total == 0
            and datetime_total == 0
        )
        file_results[dataset] = {
            "filename": path.name,
            "schema": schema,
            "identifier_violations": identifiers,
            "identifier_violation_total": identifier_total,
            "categorical_violations": categories,
            "categorical_violation_total": categorical_total,
            "datetime_parse_failures": datetimes,
            "datetime_parse_failure_total": datetime_total,
            "full_row_duplicates": full_row_duplicates,
            "status": "PASS" if passed else "FAIL",
        }

    all_file_checks = all(item["status"] == "PASS" for item in file_results.values())
    status = "PASS" if checksums["all_match"] and all_file_checks else "FAIL"

    report: dict[str, Any] = {
        "stage": STAGE_NAME,
        "generated_at_utc": utc_now_iso(),
        "status": status,
        "data_classification": DATA_CLASSIFICATION,
        "raw_dir": paths.report_path(paths.raw_dir),
        "manifest_path": paths.report_path(paths.manifest_path),
        "checksums": checksums,
        "files": file_results,
        "summary": {
            "checksums_pass": checksums["all_match"],
            "all_schema_rows_match": all(
                item["schema"]["rows_match"] for item in file_results.values()
            ),
            "all_schema_columns_match": all(
                item["schema"]["columns_match"] for item in file_results.values()
            ),
            "total_empty_cells": sum(
                item["schema"]["empty_cells"] for item in file_results.values()
            ),
            "total_full_row_duplicates": sum(
                item["full_row_duplicates"] for item in file_results.values()
            ),
            "total_identifier_violations": sum(
                item["identifier_violation_total"]
                for item in file_results.values()
            ),
            "total_datetime_parse_failures": sum(
                item["datetime_parse_failure_total"]
                for item in file_results.values()
            ),
        },
    }
    return report, frames
