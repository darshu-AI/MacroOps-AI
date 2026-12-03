# MacroOps AI — Stage 1 Corrective Report

**Project:** MacroOps AI – GenAI-Powered Fulfillment & Last-Mile Operations Intelligence Platform  
**Phase:** Phase 03 – GenAI Research  
**Stage:** Stage 1 corrective stage  
**Authority:** Separate explicit user approval for the five high-priority findings in `docs/03a_stage1_final_review.md`  
**Date:** 2026-12-01  
**Status:** Corrective stage complete. **STOP maintained. Stage 2 not started.**  
**Data classification:** Synthetic demonstration data; not real company data. **[README]**

## 1. Scope and outcome

This corrective stage addressed **only** H-1 through H-5 from the final read-only review:

1. SLA rule status derivation.
2. SQLite-to-CSV test coverage.
3. B-08 snapshot-timing data flags.
4. B-10 unresolved-rule documentation consistency.
5. Original-value preservation test correctness.

No Operations Dashboard, Order SLA Monitoring service, Exception Management module, AI/ML training, RAG/GenAI assistant, external LLM call, paid API, credential, deployment or Git initialization was created or started. No dependency was installed. Stdlib `unittest` was used.

**Result:** all five authorized corrections were implemented and verified. The full suite increased from 23 to **33 tests**, all passing. Raw datasets remain byte-identical to the authoritative manifest.

---

# 2. Corrections implemented

## 2.1 H-1 — SLA rule status now derives from the actual timestamp-match flag

**Problem:** `sla_rule_status` was assigned from the Cancelled/Failed exception mask alone. It labelled every non-exception row as a timestamp-rule match without checking `sla_label_matches_timestamp_rule`.

**Correction:**

- `src/macroops/data/curation.py` now derives `sla_rule_status` with nested conditional logic:
  - Cancelled/Failed → `SUPPLIED_LABEL_PRESERVED_SLA_RULE_UNRESOLVED`
  - otherwise timestamp match true → `SUPPLIED_LABEL_PRESERVED_TIMESTAMP_RULE_MATCH`
  - otherwise → `SUPPLIED_LABEL_CONFLICTS_TIMESTAMP_RULE_REVIEW_REQUIRED`
- No SLA rule was invented for Cancelled or Failed orders.
- The supplied `sla_breached` value remains preserved unchanged.

**Verified result:**

| `sla_rule_status` | Rows |
| --- | ---: |
| `SUPPLIED_LABEL_PRESERVED_TIMESTAMP_RULE_MATCH` | 97,449 |
| `SUPPLIED_LABEL_PRESERVED_SLA_RULE_UNRESOLVED` | 2,551 |
| `SUPPLIED_LABEL_CONFLICTS_TIMESTAMP_RULE_REVIEW_REQUIRED` | 0 |

The Cancelled/Failed cohort remains 2,551 rows. No breach label was changed.

**Test coverage:** `tests/test_curation.py::test_sla_rule_status_derived_from_timestamp_match_flag`.

## 2.2 H-2 — SQLite tables are now tested against curated CSVs

**Problem:** Existing tests only checked that the SQLite database existed and was non-empty. No test compared schemas, row counts or values against curated CSVs.

**Correction:**

- Created `tests/test_sqlite_parity.py`.
- Added tests for:
  - presence of all five curated tables plus `stage1_quality_summary` and `stage1_lineage`;
  - identical column names and order;
  - identical row counts;
  - cell-by-cell value equality after normalizing:
    - CSV `True`/`False` to SQLite `1`/`0`;
    - numeric strings to SQLite numeric values with tolerance `1e-9`;
    - all other values as strings.
- The database is opened in read-only URI mode.

**Verified result:** 6/6 SQLite parity tests pass. All five curated tables match their corresponding curated CSVs.

## 2.3 H-3 — B-08 snapshot timing is now explicitly flagged

**Problem:** Inventory and workforce had no data-level indication that snapshot timing was unknown. B-08 existed only in documentation and lineage.

**Correction:**

- Added two columns to both `inventory_curated` and `workforce_curated`:
  - `snapshot_timing_status = SNAPSHOT_TIMING_UNKNOWN`
  - `snapshot_timestamp_present = False`
- Added `C-19` to the applied-rule register in `src/macroops/constants.py` and `scripts/build_curated_data.py`.
- Added a `snapshot_timing` block to `reports/stage1/direct_checks.json`.
- Documented both columns in `docs/data/curated_data_dictionary.md`.
- No timestamp was inferred or invented.

**Verified result:**

| Dataset | Rows | `snapshot_timing_status` | `snapshot_timestamp_present` |
| --- | ---: | --- | --- |
| Inventory | 40,000 | `SNAPSHOT_TIMING_UNKNOWN` in 40,000 rows | `False` in 40,000 rows |
| Workforce | 10,000 | `SNAPSHOT_TIMING_UNKNOWN` in 10,000 rows | `False` in 10,000 rows |

B-08 remains unresolved as a business decision; only its data-quality representation was added.

**Test coverage:** `tests/test_curation.py::test_snapshot_timing_unknown_flags` and `tests/test_lineage.py::test_snapshot_timing_rule_recorded`.

## 2.4 H-4 — B-10 restored to unresolved business-rule records

**Problem:** B-10 “SOP scope and approval” was recorded in `docs/02_project_readiness.md` but omitted from Stage 1 lineage, transform log and execution report.

**Correction:**

- Added B-10 to `UNRESOLVED_BUSINESS_RULES` in `src/macroops/constants.py` as:
  - `B-10 SOP scope and approval - DEFERRED_OUT_OF_STAGE1_SCOPE; RAG not authorized in Stage 1`
- Rebuilt lineage so `reports/stage1/transform_log.json` now records all 12 unresolved rules, B-01 to B-12.
- Added the unresolved-register explanation to `docs/data/stage1_lineage.md`.
- Added B-10 to the unresolved table in `docs/03_stage1_execution_report.md`.
- Added a corrective-stage note to `docs/03a_stage1_final_review.md` so the historical review is not mistaken for current status.

**Verified result:** transform log contains 12 unresolved rules, including B-10 marked `DEFERRED_OUT_OF_STAGE1_SCOPE`.

**Test coverage:** `tests/test_lineage.py::test_b10_recorded_as_deferred`.

## 2.5 H-5 — Original-value preservation test corrected

**Problem:** `test_original_columns_and_values_unchanged` checked only original column names and order, despite its name claiming value verification.

**Correction:**

- Rewrote the test in `tests/test_curation.py`.
- It now compares, for all five datasets:
  - dataset row count against raw;
  - original column names and order;
  - every original column value against the raw CSV using `DataFrame.equals` after resetting indices.

**Verified result:** targeted run passed 1/1 test. Full-suite run also passed.

---

# 3. Files created or modified

## 3.1 Created

```text
tests/test_sqlite_parity.py
docs/03b_stage1_corrective_report.md
```

## 3.2 Modified source, scripts and tests

```text
src/macroops/constants.py
src/macroops/data/curation.py
scripts/build_curated_data.py
tests/test_curation.py
tests/test_lineage.py
```

## 3.3 Modified documentation and evidence index

```text
docs/03_stage1_execution_report.md
docs/03a_stage1_final_review.md
docs/data/curated_data_dictionary.md
docs/data/stage1_lineage.md
reports/stage1/README.md
```

## 3.4 Regenerated outputs and evidence

Curated outputs were rebuilt because the curation logic and curated schema changed.

```text
Datasets/processed/orders_curated.csv
Datasets/processed/inventory_curated.csv
Datasets/processed/picking_curated.csv
Datasets/processed/delivery_curated.csv
Datasets/processed/workforce_curated.csv
reports/data/analytics.sqlite
```

Stage 1 evidence regenerated by the approved commands:

```text
reports/stage1/raw_preflight.json
reports/stage1/raw_preflight.md
reports/stage1/transform_log.json
reports/stage1/curated_summary.json
reports/stage1/relationship_validation.json
reports/stage1/direct_checks.json
reports/stage1/contradiction_resolution.json
reports/stage1/contradiction_resolution.md
reports/stage1/curated_validation.json
reports/stage1/curated_validation.md
reports/stage1/validation_results.txt
reports/stage1/test_results.txt
```

Python bytecode caches may have been refreshed automatically during test execution; they are not source deliverables.

## 3.5 Not modified

```text
Datasets/Dummy Data _Phase 03/*
```

No raw file was written, renamed, replaced or removed.

---

# 4. Raw checksum verification

The six authoritative checksums in `docs/data/raw_manifest.sha256` were verified **before** and **after** the corrective work. Both checks returned 6/6 MATCH.

| File | SHA-256 | Before | After |
| --- | --- | --- | --- |
| `README.txt` | `ce38494699038ca440d40217c6bc74ccf97097d09be32098da9b6d8e2cb370de` | MATCH | MATCH |
| `delivery.csv` | `f4c19c0f846e79a14fbff23e29fb313bf0ee2cf5f0529feeb1220b00ed4271e3` | MATCH | MATCH |
| `inventory.csv` | `718d07e1b0a99de197c1d5ea36fa369a2ba89d3bdd433ab5d4ef3fcdd73b015e` | MATCH | MATCH |
| `orders.csv` | `062d3bd398745301ee9cda59d2e6b156f8ff37715f4644c41c50e14f163dfb5b` | MATCH | MATCH |
| `picking.csv` | `650944cb3b08774a80f7e22b66bfd2fa816ed36b62e0290d96534581b9c57a55` | MATCH | MATCH |
| `workforce.csv` | `8b65f6091eec1208f3f35fac345904b3996ef8b4872382be3aeb3ce01115c813` | MATCH | MATCH |

No unexpected raw file was found.

---

# 5. Validation and test results

## 5.1 Commands executed

```powershell
python scripts/validate_raw_data.py
python scripts/build_curated_data.py
python scripts/validate_curated_data.py
python -m unittest discover -s tests -v
python -m unittest discover -s tests -p "test_sqlite_parity.py" -v
python -m unittest discover -s tests -p "test_curation.py" -k test_original_columns_and_values_unchanged -v
```

## 5.2 Results

| Check | Result |
| --- | --- |
| Raw preflight | `PREFLIGHT_PASS` |
| Curated rebuild | `STAGE1_BUILD_COMPLETE` |
| Curated validation | `CURATED_VALIDATION_PASS` |
| Validation errors | 0 |
| Full unittest suite | **33 tests, OK** |
| Full-suite failures | 0 |
| Full-suite errors | 0 |
| SQLite parity tests | **6 tests, OK** |
| Original-value preservation test | **1 test, OK** |
| Curated output hashes in transform log | MATCH |
| Final raw checksum manifest | 6/6 MATCH |

Full-suite timing recorded in `reports/stage1/test_results.txt`: **31.500 seconds**.

## 5.3 Test distribution

| Test file | Tests |
| --- | ---: |
| `tests/test_curation.py` | 8 |
| `tests/test_lineage.py` | 7 |
| `tests/test_preflight.py` | 5 |
| `tests/test_relationships.py` | 7 |
| `tests/test_sqlite_parity.py` | 6 |
| **Total** | **33** |

## 5.4 Coverage of the five corrections

| Finding | Verifying test(s) | Result |
| --- | --- | --- |
| H-1 SLA rule status | `test_sla_rule_status_derived_from_timestamp_match_flag` | PASS |
| H-2 SQLite parity | Six `TestSqliteParity` tests | PASS 6/6 |
| H-3 snapshot timing | `test_snapshot_timing_unknown_flags`, `test_snapshot_timing_rule_recorded` | PASS |
| H-4 B-10 register | `test_b10_recorded_as_deferred` | PASS |
| H-5 original values | `test_original_columns_and_values_unchanged` | PASS |

---

# 6. Curated CSV and SQLite validation

## 6.1 Preserved records

| Dataset | Raw rows | Curated rows | Original columns | Added columns | Total columns |
| --- | ---: | ---: | ---: | ---: | ---: |
| Orders | 100,000 | 100,000 | 10 | 14 | 24 |
| Inventory | 40,000 | 40,000 | 7 | 11 | 18 |
| Picking | 25,000 | 25,000 | 7 | 11 | 18 |
| Delivery | 25,000 | 25,000 | 7 | 14 | 21 |
| Workforce | 10,000 | 10,000 | 6 | 14 | 20 |
| **Total** | **200,000** | **200,000** | — | — | — |

No record was removed, deduplicated, imputed, relabelled or silently corrected. Every curated row retains `source_row_number` and `data_classification = SYNTHETIC_DEMONSTRATION_DATA`.

## 6.2 SQLite

`reports/data/analytics.sqlite` contains seven tables:

```text
orders_curated
inventory_curated
picking_curated
delivery_curated
workforce_curated
stage1_quality_summary
stage1_lineage
```

Final evidence counts:

- `stage1_quality_summary`: 30 rows.
- `stage1_lineage`: 14 rows.
- Transform status: `PASS`.
- Applied rule IDs include the new `C-19`.
- Unresolved business rules: 12.
- Curated CSV hashes match `transform_log.json`.

All five curated SQLite tables match their curated CSV counterparts cell-for-cell after documented boolean and numeric normalization.

---

# 7. Remaining unresolved business rules

All remaining items are preserved as flags, documentation or deferred scope. No unresolved rule was converted into an assumed business rule.

| ID | Status | Current Stage 1 representation |
| --- | --- | --- |
| B-01 | Open | Cancelled orders remain in `EXCEPTION_COHORT_UNRESOLVED`. |
| B-02 | Open | Failed orders remain in `EXCEPTION_COHORT_UNRESOLVED`. |
| B-03 | Open | Delivery timestamp mismatch and authority unresolved flags retained. |
| B-04 | Open | Supplied delay preserved; derived delay and mismatch flags retained. |
| B-05 | Open | Pick-end/assignment ordering flag retained. |
| B-06 | Open | Workforce duplicates and attribute conflicts retained; no deduplication. |
| B-07 | Open | Zero direct matches retained; no crosswalk inferred. |
| B-08 | Open | Explicit `SNAPSHOT_TIMING_UNKNOWN` flags added; no timestamp invented. |
| B-09 | Open | No thresholds or escalation rules implemented. |
| B-10 | Deferred out of Stage 1 scope | Registered in unresolved rules; RAG not authorized. |
| B-11 | Open | Currency, timezone and calendar not assumed. |
| B-12 | Open | No KPI formulas or business-impact metrics implemented. |

---

# 8. Limitations and outstanding defects

The following were identified in the final review but were **not authorized** in this corrective stage and remain outstanding:

- No dependency manifest or pinned package versions.
- No negative tests for checksum drift, schema drift, parse failure or unexpected files.
- No persistent flags/tests for `pick_duration_minutes` or `assignment_delay_minutes`.
- SQLite tables still have no constraints or indexes.
- Build and validation scripts still write evidence files; they are not workspace-read-only.
- CSV read/write encoding remains implicit in some code paths.
- `format="mixed"` timestamp parsing remains version-sensitive.
- Build output writes are sequential rather than atomically staged.
- `docs/03a_stage1_final_review.md` remains a historical snapshot; it now contains a note directing readers to this corrective report.

These limitations do not affect the five authorized corrections or the verified integrity of the 200,000 preserved records.

---

# 9. Closeout confirmation

**[VERIFIED]** This corrective stage is complete:

- All five authorized high-priority findings were corrected.
- Raw checksums matched before and after the work: 6/6.
- All 200,000 records remain present and unchanged in original columns.
- No deduplication, imputation, removal, relabelling or silent correction occurred.
- Curated validation passed.
- SQLite parity passed for all five curated tables.
- The full unittest suite passed: 33/33.
- No dependency was installed.
- No Stage 2 or P0 application module was started.
- No Git repository was initialized.

**STOP maintained.** Stage 2 and all P0 application work require separate explicit approval.
