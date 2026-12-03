# Stage 1 Evidence Index

Generated for **Stage 1 — Data Foundation and Curated Analytical Layer**.

All artifacts are derived from synthetic demonstration data. No raw file was modified. The authoritative execution report is `docs/03_stage1_execution_report.md`.

## Raw integrity

| File | Contents |
| --- | --- |
| `raw_preflight.json` | Machine-readable checksum, schema, null, identifier and timestamp checks. |
| `raw_preflight.md` | Human-readable preflight summary. |

## Build lineage

| File | Contents |
| --- | --- |
| `transform_log.json` | Authoritative lineage: source hashes, rule IDs, row counts, output hashes, unresolved rules. |
| `curated_summary.json` | Curated row counts, original/added columns and quality flag counts. |
| `direct_checks.json` | Coverage, workforce, timeline, delay, inventory accuracy and SLA status checks. |
| `relationship_validation.json` | Key, orphan, store coverage and resource-link checks. |
| `contradiction_resolution.json` | Machine-readable direct resolutions of audit-report contradictions. |
| `contradiction_resolution.md` | Human-readable direct resolutions. |

## Validation

| File | Contents |
| --- | --- |
| `curated_validation.json` | Machine-readable post-build validation. |
| `curated_validation.md` | Human-readable post-build validation. |
| `validation_results.txt` | Validator console output: `CURATED_VALIDATION_PASS`. |
| `test_results.txt` | Unittest console output: 33 tests, `OK`. |

## Reproduce

```powershell
python scripts/validate_raw_data.py
python scripts/build_curated_data.py
python scripts/validate_curated_data.py
python -m unittest discover -s tests -v
```

Related documentation:

- `docs/03_stage1_execution_report.md`
- `docs/data/curated_data_dictionary.md`
- `docs/data/stage1_lineage.md`
- `reports/data/analytics.sqlite`
