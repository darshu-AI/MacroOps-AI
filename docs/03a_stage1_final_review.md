# MacroOps AI — Stage 1 Final Read-Only Technical Review

**Project:** MacroOps AI – GenAI-Powered Fulfillment & Last-Mile Operations Intelligence Platform  
**Phase:** Phase 03 – GenAI Research  
**Stage reviewed:** Stage 1 — Data Foundation and Curated Analytical Layer  
**Review date:** 2026-12-01  
**Review type:** Final read-only technical review  
**Status:** Stage 1 STOP maintained. Stage 2 not started.  
**Data classification:** Synthetic demonstration data; not real company data. **[README]**

> **Corrective-stage note:** High-priority findings H-1 to H-5 were subsequently fixed under a separate explicit authorization. This document remains the historical review record; current status and evidence are in `docs/03b_stage1_corrective_report.md`.

## Purpose and method

This review inspected the completed Stage 1 implementation **without modifying code, datasets, reports, or the SQLite database**. The only file created by this review is this document, as explicitly requested.

Methods used:

- Read the Stage 1 source modules, build/validation scripts, constants and all four test files.
- Independently recomputed key flags from the raw CSVs.
- Rebuilt curated frames in memory and compared every generated column with the saved curated CSVs.
- Opened `reports/data/analytics.sqlite` in read-only mode and compared every curated CSV cell with its corresponding SQLite table.
- Checked raw checksums against `docs/data/raw_manifest.sha256`.
- Enumerated unresolved business-rule coverage across code, curated outputs and documentation.
- Searched source/scripts for dashboard, SLA monitoring, exception management, RAG and credential implementations.

Build and validation scripts were **not rerun** because they write evidence files. The previously generated evidence was inspected instead.

## Evidence labels

- **[VERIFIED]** — recomputed directly from raw CSVs or generated artifacts during this review.
- **[README]** — stated in `Datasets/Dummy Data _Phase 03/README.txt`.
- **[EVIDENCE]** — taken from existing Stage 1 evidence files.
- **[CONFIRM]** — requires a user/source-owner decision.
- **[REVIEW]** — finding from this review.

---

## Executive conclusion

**[VERIFIED]** Stage 1 is materially sound and non-destructive:

- All 200,000 original rows and all original column values are preserved exactly.
- All derived columns reproduce the implementation logic exactly.
- All five curated SQLite tables match the curated CSVs cell-for-cell after type normalization.
- Raw checksums still match the authoritative manifest.
- No dashboard, SLA monitoring module or exception management implementation exists.
- Synthetic-data warnings are present in documentation and in every curated row, including SQLite.

**Critical issues found: none.**

Important issues remain before Stage 2, mainly around regression coverage and unresolved-rule documentation consistency. These are recommendations only; no corrections were applied.

---

# 1. Review findings

## 1.1 Original columns retain original values

**[VERIFIED]** All original columns were copied unchanged.

| Dataset | Rows | Original columns in original order | Raw values identical | Empty cells | Added columns |
| --- | ---: | --- | --- | ---: | ---: |
| `orders` | 100,000 | Yes | Yes | 0 | 14 |
| `inventory` | 40,000 | Yes | Yes | 0 | 9 |
| `picking` | 25,000 | Yes | Yes | 0 | 11 |
| `delivery` | 25,000 | Yes | Yes | 0 | 14 |
| `workforce` | 10,000 | Yes | Yes | 0 | 12 |

Every curated row also has:

- `source_row_number` as a 1-based sequence matching source order. **[VERIFIED]**
- `data_classification = SYNTHETIC_DEMONSTRATION_DATA`. **[VERIFIED]**

Raw checksums: **6/6 match** `docs/data/raw_manifest.sha256`; no missing or unexpected raw files. **[VERIFIED]**

Raw files were not modified. Curated CSV bytes differ from raw CSV bytes by design because columns were appended.

## 1.2 Derived columns and quality flags

**[VERIFIED]** Rebuilding curated frames in memory from the raw CSVs produced **no mismatches** against the saved curated CSVs in any dataset or any added column.

### Orders

| Check | Result |
| --- | ---: |
| Timestamp parse OK | 100,000 / 100,000 |
| `sla_breached` equals `actual_delivery_time > promised_time` | 100,000 / 100,000 |
| Supplied delay differs from timestamp-derived delay by >0.1 min | 9,875 |
| Maximum absolute delay difference | 10.86948 min |
| Breached rows with supplied delay `0.0` | 266 |
| `EXCEPTION_COHORT_UNRESOLVED` (Cancelled/Failed) | 2,551 |
| `DELIVERED_STATUS_COHORT_PROVISIONAL` | 97,449 |
| Orders with both picking and delivery records | 25,000 |
| Orders with neither record | 75,000 |
| Partial coverage / orphan records | 0 |

**Finding:** Cancelled/Failed orders are correctly segmented as unresolved. No SLA rule was assumed. **[VERIFIED]**  
**Finding:** The delay magnitude remains unreconciled and is explicitly flagged. **[VERIFIED]**  
**Finding:** The supplied SLA label matches the timestamp rule in all rows, but strict positive-delay agreement is 99,734/100,000 because 266 breached rows have delay `0.0`. **[VERIFIED]**

### Inventory

| Check | Result |
| --- | ---: |
| `stock_variance = physical_stock - system_stock` | 40,000 / 40,000 |
| Accuracy formula at supplied one-decimal precision | 40,000 / 40,000 |
| Accuracy bit/float-exact matches before rounding | 23,277 / 40,000 |
| Maximum absolute pre-rounding accuracy difference | 0.05 percentage points |
| Negative stock variance retained as valid | 19,021 rows |
| Stockout flag agrees with `physical_stock = 0` | 40,000 / 40,000 |

**Finding:** The accuracy formula handling is correct: the supplied column has one decimal place, and the curated flag correctly tests at that precision. **[VERIFIED]**

### Picking

| Check | Result |
| --- | ---: |
| Timestamp parse OK | 25,000 / 25,000 |
| `order_time <= pick_start` | 25,000 / 25,000 |
| `pick_start <= pick_end` | 25,000 / 25,000 |
| `items_picked + items_missing = orders.item_count` | 25,000 / 25,000 |
| Rows with `items_missing > 0` | 2,920 |
| Direct `picker_id` → `employee_id` matches | 0 |

Additional review check **[VERIFIED]**: the supplied `pick_duration_minutes` equals `pick_end - pick_start` at one decimal place in **25,000/25,000** rows. However, no persistent curated flag was created for this field. See M-2.

### Delivery

| Check | Result |
| --- | ---: |
| Timestamp parse OK | 25,000 / 25,000 |
| `pick_end <= assignment_time` | 994 true; 24,006 false |
| `assignment_time <= pickup_time` | 25,000 / 25,000 |
| `pickup_time <= delivery_time` | 25,000 / 25,000 |
| `delivery_time` equals `orders.actual_delivery_time` | 0 / 25,000 |
| `delivery_time` mismatch flag | 25,000 / 25,000 |
| `delivery_time_authority_unresolved` | 25,000 / 25,000 |
| Direct `rider_id` → `employee_id` matches | 0 |

Additional review check **[VERIFIED]**: the supplied `assignment_delay_minutes` equals `assignment_time - orders.order_time` at one decimal place in **25,000/25,000** rows. However, no persistent curated flag was created for this field. See M-2.

**Finding:** The delivery timestamp conflict is preserved, not corrected. **[VERIFIED]**

### Workforce

| Check | Result |
| --- | ---: |
| Rows / distinct employee IDs | 10,000 / 2,456 |
| Repeated employee ID values | 2,287 |
| Duplicate rows above first occurrence | 7,544 |
| Rows involved in repeated IDs | 9,831 |
| Maximum occurrences for one ID | 13 |
| Rows flagged `UNRESOLVED_DUPLICATE_ID` | 9,831 |
| Rows flagged `UNIQUE_IN_FILE` | 169 |
| Rows with any attribute conflict | 9,831 |
| Rows with crosswalk-required status | 10,000 |

Per-attribute conflicts among repeated IDs: role 2,131; store_id 2,282; shift 2,134; tasks_completed 2,269; tasks_pending 2,239. **[VERIFIED]**

**Finding:** Workforce rows were not deduplicated. **[VERIFIED]**

## 1.3 SQLite database vs curated CSVs

**[VERIFIED]** `reports/data/analytics.sqlite` was opened read-only. All five curated tables match the corresponding CSVs exactly after normalizing CSV booleans (`True`/`False`) to SQLite integers (`1`/`0`) and numeric strings to numbers.

| Table | CSV rows | SQLite rows | Columns match | Cell mismatches | Max numeric difference |
| --- | ---: | ---: | --- | --- | ---: |
| `orders_curated` | 100,000 | 100,000 | Yes | 0 | 0.0 |
| `inventory_curated` | 40,000 | 40,000 | Yes | 0 | 0.0 |
| `picking_curated` | 25,000 | 25,000 | Yes | 0 | 0.0 |
| `delivery_curated` | 25,000 | 25,000 | Yes | 0 | 0.0 |
| `workforce_curated` | 10,000 | 10,000 | Yes | 0 | 0.0 |

Additional tables:

- `stage1_quality_summary`: 28 rows; matches `curated_summary.json`. **[VERIFIED]**
- `stage1_lineage`: 14 rows. **[VERIFIED]**

All five curated tables have `data_classification = SYNTHETIC_DEMONSTRATION_DATA` on every row. **[VERIFIED]**

## 1.4 Unit tests inspected

**[EVIDENCE]** `reports/stage1/test_results.txt` records **23 tests, OK**.

| File | Tests |
| --- | ---: |
| `tests/test_preflight.py` | 5 |
| `tests/test_curation.py` | 6 |
| `tests/test_lineage.py` | 5 |
| `tests/test_relationships.py` | 7 |
| **Total** | **23** |

Important observation **[REVIEW]**: `test_original_columns_and_values_unchanged` checks column names/order only; it does **not** compare raw values. Value equality is checked by `scripts/validate_curated_data.py`, but not by the unit suite. See H-5.

## 1.5 Unresolved business-rule flagging

Rules B-01 to B-07 are consistently represented in data flags or columns. **[VERIFIED]**

| Rule | Data-level flag/column | Documentation/lineage | Assessment |
| --- | --- | --- | --- |
| B-01 Cancelled SLA treatment | `sla_status_cohort_provisional`, `sla_rule_status` | Yes | Consistent |
| B-02 Failed SLA treatment | Same as B-01 | Yes | Consistent |
| B-03 Authoritative delivery timestamp | `delivery_time_authority_unresolved`, equality/mismatch flags | Yes | Consistent |
| B-04 Delivery-delay formula | `delay_minutes_difference`, `delay_magnitude_mismatch_gt_0_1min` | Yes | Consistent |
| B-05 Pick/assignment ordering | `pick_end_le_assignment` | Yes | Consistent |
| B-06 Workforce identity | repeated/conflict flags, `workforce_identity_status` | Yes | Consistent |
| B-07 Picker/rider crosswalk | direct-match flags, link-status columns | Yes | Consistent |
| B-08 Inventory/workforce snapshot timing | **None found** | Yes | **Partial — see H-3** |
| B-09 Exception thresholds | Not applicable; no rules implemented | Yes | Documentation-only; acceptable for Stage 1 |
| B-10 SOP scope/approval | Not applicable; RAG out of scope | **Missing from Stage 1 records** | **Inconsistent — see H-4** |
| B-11 Currency/timezone/calendar | Not applicable to row-level flags | Yes | Documentation-only |
| B-12 KPI definitions | Not applicable; no KPIs calculated | Yes | Documentation-only |

Snapshot/timing-related column search across all curated CSVs returned **no columns**. **[VERIFIED]**

B-10 is recorded only in `docs/02_project_readiness.md`; it is omitted from `reports/stage1/transform_log.json` and `docs/03_stage1_execution_report.md`. **[REVIEW]**

## 1.6 Synthetic-data warning

**[VERIFIED]** The warning is present in:

- Raw source: `Datasets/Dummy Data _Phase 03/README.txt` — “All data is synthetic and should not be treated as real company data.”
- Documentation: `docs/00_workspace_audit.md`, `docs/01_dataset_audit.md`, `docs/02_project_readiness.md`, `docs/03_stage1_execution_report.md`, `docs/data/data_dictionary.md`, `docs/data/relationships_er.md`, `docs/data/proposed_cleaning_rules.md`, `docs/data/curated_data_dictionary.md`, `docs/data/stage1_lineage.md`.
- Stage 1 reports: `raw_preflight.md`, `curated_validation.md`, `contradiction_resolution.md`, `reports/stage1/README.md`.
- Every curated CSV row via `data_classification`.
- Every curated SQLite row via the same column.

No finding.

## 1.7 Absence of dashboard, SLA monitoring and exception management

**[VERIFIED]** No implementation exists for:

- Operations Dashboard or Streamlit/FastAPI/uvicorn application code.
- Order SLA Monitoring service, alerting, escalation or scheduler.
- Exception Management rule engine, thresholds, states or workflow.
- RAG Assistant, embeddings, vector store, SOP ingestion or external LLM calls.
- Credentials, API keys, secrets, paid API usage or deployment artifacts.

The only related code strings are:

- `sla_status_summary` in `coverage.py`, which is a validation/reporting function, not monitoring.
- `EXCEPTION_STATUS_VALUES`, used only to segment Cancelled/Failed rows.
- A lineage note stating Stage 2 was not started.

No finding.

## 1.8 Security, maintainability, reproducibility and data-integrity observations

### Security

- `yaml.safe_load` is used; no unsafe deserialization. **[VERIFIED]**
- No credentials, secrets, external endpoints or paid API calls found. **[VERIFIED]**
- `configs/paths.yaml` could point to an absolute path outside the project if edited; current config uses relative paths and no issue was observed. **[REVIEW — Low]**
- No formula-injection-like values were observed in raw string fields; CSV output still relies on controlled input. **[REVIEW — Low]**

### Maintainability

- Hard-coded schemas/row counts are appropriate for this fixed dataset snapshot but brittle if inputs change. **[REVIEW — Low]**
- `sla_rule_status` is assigned from the exception mask alone, not from `sla_label_matches_timestamp_rule`; currently harmless because all 100,000 labels match, but fragile. See H-1. **[VERIFIED]**
- Boolean columns are written to CSV as `True`/`False` strings and to SQLite as `1`/`0`; validator compares exact strings. See M-3. **[VERIFIED]**
- If a future direct picker/rider match appears, `picker_workforce_link_status` would say `DIRECT_MATCH_REVIEW_REQUIRED`, while workforce rows still say `CROSSWALK_REQUIRED_NO_DIRECT_MATCH`. Currently all matches are zero. See M-4. **[REVIEW]**
- Build writes outputs sequentially; an interruption could leave partial evidence. See M-8. **[REVIEW]**

### Reproducibility

- No `requirements.txt`, `pyproject.toml`, `setup.py` or lock file exists. See M-1. **[VERIFIED]**
- Timestamp parsing uses pandas `format="mixed"` with no timezone assumption; version-sensitive. See M-7. **[REVIEW]**
- CSV read/write does not explicitly set encoding. **[REVIEW — Low]**
- Evidence logs contain absolute local paths and generated UTC timestamps; this is expected but environment-specific. **[REVIEW — Low]**

### Data integrity

- Non-destructive curation verified. **[VERIFIED]**
- SQLite mirrors curated CSVs exactly. **[VERIFIED]**
- No SQL constraints or indexes were created; acceptable for a Stage 1 materialized layer but a consideration for later use. **[REVIEW — Medium]**

---

# 2. Issue register

## Critical

**None found.** No data loss, silent correction, Stage 2 implementation, credential exposure or corruption was identified.

## High

### H-1 — `sla_rule_status` is not derived from the actual match flag

`_curate_orders()` sets all non-exception rows to `SUPPLIED_LABEL_PRESERVED_TIMESTAMP_RULE_MATCH` without checking `sla_label_matches_timestamp_rule`. Current data makes this correct, but a future mismatch would be mislabelled.

**Recommendation:** derive `sla_rule_status` from both the exception mask and the match flag, with an explicit review/conflict label for mismatches.

### H-2 — SQLite table contents are not unit-tested

The validator checks only that `analytics.sqlite` exists and is non-empty. No test compares SQLite rows/columns/cells with curated CSVs. This review performed that check manually and it passed, but there is no regression guard.

**Recommendation:** add a unit/integration test comparing all five curated tables to curated CSVs after type normalization.

### H-3 — B-08 snapshot timing has no data-level flag

Inventory and workforce have no timestamp/source-snapshot marker, and no curated column records that point-in-time semantics are unresolved. The rule is documented and in the transform log, but not consistently flagged in the analytical layer.

**Recommendation:** add an explicit snapshot-status marker/column or a queryable table-level unresolved-rule record for inventory and workforce.

### H-4 — B-10 omitted from Stage 1 unresolved-rule records

`docs/02_project_readiness.md` records B-10 “SOP scope and approval”. It is absent from `transform_log.json` and `docs/03_stage1_execution_report.md`. RAG is out of Stage 1 scope, so omission is defensible only if labelled as deferred/out-of-scope.

**Recommendation:** add B-10 as `DEFERRED_OUT_OF_STAGE1_SCOPE` in Stage 1 lineage/report rather than omitting it.

### H-5 — Unit test name overstates value-integrity coverage

`test_original_columns_and_values_unchanged` checks only column names/order. Raw value equality is checked by the validator but not by the unittest suite.

**Recommendation:** extend this test to compare raw and curated original-column values row-by-row.

## Medium

- **M-1:** No dependency manifest or version pins; `pandas`, `numpy` and `PyYAML` are required but not declared.
- **M-2:** Supplied `pick_duration_minutes` and `assignment_delay_minutes` were verified in this review at one-decimal precision but have no persistent curated flags or tests.
- **M-3:** CSV booleans are serialized as `True`/`False`; validator relies on exact string comparison.
- **M-4:** Picker/rider link-status conditional branches are inconsistent with the constant workforce crosswalk status if direct matches ever appear.
- **M-5:** No unit tests for several key curated flags: delay mismatch, coverage labels, inventory flags, workforce per-attribute conflict flags, or `source_row_number` sequence.
- **M-6:** No negative tests for malformed timestamps, missing columns, checksum drift or unexpected raw files.
- **M-7:** `format="mixed"` parsing and lack of timezone documentation create version/interpretation risk.
- **M-8:** Build outputs are written sequentially without atomic staging.
- **M-9:** SQLite tables have no constraints or indexes; acceptable now, but future consumers could assume a stronger schema than exists.

## Low

- **L-1:** Absolute local paths are embedded in evidence logs.
- **L-2:** `__pycache__` directories exist from prior Python runs; not source artifacts.
- **L-3:** CSV read/write encoding is implicit rather than explicit.
- **L-4:** `validate_curated_data.py` writes evidence files; it is read-only with respect to raw data, but not workspace-read-only.
- **L-5:** Expected schemas and row counts are hard-coded in `constants.py`.

---

# 3. Test coverage gaps

Priority order:

1. **Raw value equality in unittest** — fix the misleading test named `test_original_columns_and_values_unchanged`.
2. **SQLite parity test** — compare every curated CSV cell to its SQLite table.
3. **Derived-formula tests** — recompute each added flag from raw data and compare with curated output.
4. **Cancelled/Failed SLA tests** — assert 2,551 unresolved-cohort rows, 2,282 supplied breaches, and no applied rule.
5. **Delivery timestamp tests** — assert 0 equality flags, 25,000 mismatch flags and 25,000 authority-unresolved flags.
6. **Delay tests** — assert 9,875 mismatch flags and preserve the 266 breached-zero-delay cases.
7. **Coverage tests** — assert 25,000 `BOTH_PICKING_DELIVERY` and 75,000 `ORDER_ONLY` labels in curated orders, not only in raw summaries.
8. **Workforce tests** — assert per-attribute conflict flags and no deduplication.
9. **Inventory tests** — assert variance, one-decimal accuracy, stockout and negative-variance flags.
10. **Duration-field tests** — assert `pick_duration_minutes` and `assignment_delay_minutes` at supplied precision, or document why they are not flagged.
11. **Snapshot/timing tests** — add once B-08 has a data-level representation.
12. **Negative/gate tests** — checksum drift, schema drift, parse failure, unexpected file, missing curated output.

---

# 4. Recommended corrections, if any

No correction was implemented during this review. If Stage 1 is reopened for maintenance, the recommended corrections are:

1. Correct `sla_rule_status` to use `sla_label_matches_timestamp_rule`.
2. Add a SQLite-vs-CSV parity test.
3. Strengthen the raw-value equality unit test.
4. Add a data-level snapshot/timing flag for inventory and workforce, or explicitly record B-08 as documentation-only by design.
5. Add B-10 to Stage 1 lineage/report as deferred/out-of-scope.
6. Add persistent flags/tests for the two supplied duration fields.
7. Add a dependency manifest with pinned versions and a declared Python version.
8. Make CSV encoding explicit and document the boolean serialization contract.
9. Consider atomic output writes for future builds.

None of these recommendations changes the current conclusion that Stage 1 is non-destructive and internally consistent.

---

# 5. Closeout confirmation

**[REVIEW]** I confirm that:

- No source code, test, configuration, raw dataset, curated dataset, report artifact or SQLite table was modified during this review.
- No corrections were implemented.
- No build, validation or test script that writes files was executed during this review.
- No dashboard, SLA monitoring module or exception management module was created or started.
- No external API, credential, RAG component or model-training step was used.
- The only file created is this requested review: `docs/03a_stage1_final_review.md`.

**STOP maintained.** Awaiting separate explicit approval before any Stage 2 work or correction implementation.
