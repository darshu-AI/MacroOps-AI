# MacroOps AI — Session 1 Dataset Audit and Validation Report

**Project:** MacroOps AI – GenAI-Powered Fulfillment & Last-Mile Operations Intelligence Platform  
**Organisation:** MacroEdtech  
**Phase:** Phase 03 – GenAI Research  
**Session:** Session 1 — Dataset Audit and Validation  
**Audit date:** 2026-12-01  
**Raw data location:** `Datasets/Dummy Data _Phase 03/`  
**Audit script:** `scripts/session1_data_audit.py`  
**Outputs:** `reports/data_profile/`, `docs/data/`

This report completes the approved Session 1 scope. It is a read-only audit. No original CSV file was cleaned, transformed, renamed, moved, overwritten, deleted, or supplemented with synthetic records. No model was trained, no application code was written, no dependency was installed, Git was not initialized, no credential was configured, no paid API call was made, RAG was not implemented, and no revised schedule was created.

All supplied data is **synthetic demonstration data**. It must not be presented as real company data or as evidence of actual operational performance.

## Evidence labels

- **[VERIFIED]** — computed directly from the original files by the audit script and reproducible from the run log.
- **[README]** — explicitly stated in `Datasets/Dummy Data _Phase 03/README.txt`.
- **[PDF]** — explicitly stated in the official Phase 03 PDF.
- **[INFERRED]** — interpretation derived from verified evidence, not stated by the source.
- **[ASSUMPTION]** — unconfirmed premise that must not be treated as fact.
- **[REC]** — proposed action only; not applied in Session 1.
- **[CONFIRM]** — requires user or source-owner decision before any later work.

## Executive summary

| Area | Verified conclusion |
| --- | --- |
| Files | Five expected CSV files and one README are present. Total rows: **200,000**. |
| Schemas | All five files match the expected column names and counts. |
| Missing values | **0 null cells** across all 200,000 rows and 37 columns. |
| Full-row duplicates | **0** in all five files. |
| Key integrity | `order_id` is unique in orders, picking, and delivery; `(store_id, sku_id)` is unique in inventory. `employee_id` is **not unique** in workforce. |
| Join coverage | All 25,000 picking rows and all 25,000 delivery rows map to orders, but only **25% of orders** have either operational record. The picking and delivery order sets are identical. |
| Workforce linkage | `picker_id` and `rider_id` do **not** match `employee_id`; ID namespaces differ and no crosswalk exists. |
| Target | `sla_breached` is binary and perfectly consistent with `actual_delivery_time > promised_time`, but the dataset is imbalanced: **89,674 breached (89.674%)** vs **10,326 not breached (10.326%)**. |
| Cancellation/Failed effects | All 1,795 Cancelled and 756 Failed orders have populated delivery timestamps and breach labels; 1,602 Cancelled and 680 Failed orders are labelled breached. Definition required before KPI/model use. |
| Leakage risk | Status, actual delivery time, delivery delay, picking, and delivery fields are outcome/after-event fields and must not be used as pre-order predictors. |
| Data quality defects | The main structural defects are workforce key reuse/conflict, 75% missing operational coverage, inconsistent operational timestamps, and a delivery-delay magnitude column that does not reconcile with timestamp differences. |
| Changes to raw data | None. Final preflight verified all SHA-256 checksums against the manifest. |

## 1. Scope alignment

- **[PDF]** The official Phase 03 document calls for data foundation, business analytics, AI/GenAI, product design, MVP development, testing, UAT, GenAI evaluation, deployment, and business impact measurement.
- **[VERIFIED]** Session 1 performed only dataset audit and validation needed to inform later analytics/AI work.
- **[VERIFIED]** Session 1 did not perform data cleaning, transformation, modelling, application development, RAG, deployment, or scheduling.

## 2. Input integrity and README verification

### 2.1 README verification

**[VERIFIED]** `README.txt` was read in full: 26 lines. It states:

- **[README]** The dataset is a “Synthetic Operational Dataset” generated for prototype/analytics/AI evaluation use.
- **[README]** Total rows are 200,000: orders 100,000, inventory 40,000, picking 25,000, delivery 25,000, workforce 10,000.
- **[README]** Primary relationships are `orders.order_id -> picking.order_id`, `orders.order_id -> delivery.order_id`, `orders.store_id -> inventory.store_id / workforce.store_id`, `inventory.sku_id` identifies products, and `picker_id`/`rider_id` identify operational resources.
- **[README]** Intended uses include business analytics/KPI dashboards, SLA risk prediction, exception management, AI Operations Copilot, RAG/GenAI demonstrations, UAT and GenAI evaluation.
- **[README]** All data is synthetic and must not be treated as real company data.

**[VERIFIED]** The stated row counts match the actual file row counts exactly.

### 2.2 SHA-256 checksums

The first run created `docs/data/raw_manifest.sha256`. All subsequent runs verified the existing manifest. The final preflight result was `PASS`.

| File | Size (bytes) | SHA-256 |
| --- | ---: | --- |
| `orders.csv` | 12,736,693 | `062d3bd398745301ee9cda59d2e6b156f8ff37715f4644c41c50e14f163dfb5b` |
| `inventory.csv` | 1,253,132 | `718d07e1b0a99de197c1d5ea36fa369a2ba89d3bdd433ab5d4ef3fcdd73b015e` |
| `picking.csv` | 1,994,296 | `650944cb3b08774a80f7e22b66bfd2fa816ed36b62e0290d96534581b9c57a55` |
| `delivery.csv` | 2,979,929 | `f4c19c0f846e79a14fbff23e29fb313bf0ee2cf5f0529feeb1220b00ed4271e3` |
| `workforce.csv` | 393,929 | `8b65f6091eec1208f3f35fac345904b3996ef8b4872382be3aeb3ce01115c813` |
| `README.txt` | 712 | `ce38494699038ca440d40217c6bc74ccf97097d09be32098da9b6d8e2cb370de` |

**[VERIFIED]** The checksum manifest was not changed after creation, demonstrating that the five CSV files and README remained byte-identical during the audit.

## 3. Schema, types and row counts

**[VERIFIED]** All expected columns are present in the expected order, with no missing or unexpected columns.

| File | Rows | Columns | Column names | Null cells |
| --- | ---: | ---: | --- | ---: |
| `orders.csv` | 100,000 | 10 | `order_id`, `store_id`, `order_time`, `item_count`, `order_value`, `promised_time`, `actual_delivery_time`, `status`, `sla_breached`, `delivery_delay_minutes` | 0 |
| `inventory.csv` | 40,000 | 7 | `store_id`, `sku_id`, `system_stock`, `physical_stock`, `stockout`, `stock_variance`, `inventory_accuracy_pct` | 0 |
| `picking.csv` | 25,000 | 7 | `order_id`, `picker_id`, `pick_start`, `pick_end`, `items_picked`, `items_missing`, `pick_duration_minutes` | 0 |
| `delivery.csv` | 25,000 | 7 | `order_id`, `rider_id`, `assignment_time`, `pickup_time`, `delivery_time`, `distance_km`, `assignment_delay_minutes` | 0 |
| `workforce.csv` | 10,000 | 6 | `employee_id`, `role`, `store_id`, `shift`, `tasks_completed`, `tasks_pending` | 0 |

**[VERIFIED]** All 37 columns are populated in every row. All timestamp strings parse successfully.

**[VERIFIED]** Timestamp ranges:

| File / column | Minimum | Maximum |
| --- | --- | --- |
| `orders.order_time` | 2026-09-01 00:00:00 | 2026-09-30 23:59:00 |
| `orders.promised_time` | 2026-09-01 00:21:14.385490428 | 2026-10-01 00:36:20.907566664 |
| `orders.actual_delivery_time` | 2026-09-01 00:23:44.282781348 | 2026-10-01 00:54:11.837422932 |
| `picking.pick_start` | 2026-09-01 00:05:00 | 2026-10-01 00:05:00 |
| `picking.pick_end` | 2026-09-01 00:12:19.465771662 | 2026-10-01 00:17:47.974305066 |
| `delivery.assignment_time` | 2026-09-01 00:07:36.687484242 | 2026-10-01 00:11:01.741093044 |
| `delivery.pickup_time` | 2026-09-01 00:17:35.314907346 | 2026-10-01 00:15:08.485296348 |
| `delivery.delivery_time` | 2026-09-01 00:30:08.548214808 | 2026-10-01 00:52:42.846938898 |

**[INFERRED]** The operational data is a September 2026 snapshot with a small number of timestamps crossing into October 2026 because late-stage events follow late-September orders.

A full column-by-column dictionary is in `docs/data/data_dictionary.md`.

## 4. Missing values, duplicates, invalid values and outliers

### 4.1 Missing values and duplicates

**[VERIFIED]**

| Check | Result |
| --- | --- |
| Null cells across all files | 0 |
| Full-row duplicates | 0 in every file |
| Duplicate `orders.order_id` | 0 |
| Duplicate `picking.order_id` | 0 |
| Duplicate `delivery.order_id` | 0 |
| Duplicate `inventory.(store_id, sku_id)` | 0 |
| Duplicate `workforce.employee_id` | 7,544 duplicate rows; 2,287 repeated ID values; 9,831 rows involved |

**[VERIFIED]** Identifier formats are consistent: `ORD-######`, `ST###`, `SKU####`, `PICK#####`, `RID#####`, and `EMP#####`. Zero non-conforming values were found.

### 4.2 Invalid values and internal consistency

**[VERIFIED]**

- All numeric non-signed count/value/amount/duration/distance columns have zero negative values.
- `stock_variance` is negative in 19,021 rows, but this is valid because it is a signed difference: `physical_stock - system_stock`. It is not an invalid value.
- `stock_variance` equals `physical_stock - system_stock` in all 40,000 inventory rows.
- `inventory_accuracy_pct` equals `min(physical_stock / system_stock, 1) * 100` in all 40,000 rows. In 18,985 rows where physical stock exceeds system stock, the percentage is capped at 100.
- `stockout = Yes` occurs in 3 rows and each has `physical_stock = 0`; no inconsistent stockout flags were found.
- Categorical values are closed and valid:
  - `orders.status`: `Delivered_Late` 87,392; `Delivered_On_Time` 10,057; `Cancelled` 1,795; `Failed` 756.
  - `inventory.stockout`: `No` 39,997; `Yes` 3.
  - `workforce.role`: Picker 3,380; Store Associate 2,803; Packer 2,020; Rider Coordinator 1,036; Supervisor 761.
  - `workforce.shift`: Evening 3,779; Afternoon 2,889; Morning 2,130; Night 1,202.
- In the 25,000 joined order/picking rows, `items_picked + items_missing` equals `orders.item_count` in 25,000 rows. However, `items_picked` alone differs from `item_count` in 2,920 rows.

### 4.3 Outliers

**[VERIFIED]** IQR outlier counts are descriptive only. No outlier was removed or altered.

| Column | Rows outside 1.5×IQR fences | Interpretation |
| --- | ---: | --- |
| `orders.item_count` | 2,091 high | Mostly larger baskets; plausible, not rejected. |
| `orders.order_value` | 2,005 high | Long right tail; plausible for basket values. |
| `orders.delivery_delay_minutes` | 1,257 high | Reflects the imbalanced breach-heavy target; not rejected. |
| `inventory.system_stock` | 58 low + 166 high | Bounded 14–62; not rejected. |
| `inventory.physical_stock` | 19 low + 51 high | Bounded 0–71; not rejected. |
| `inventory.inventory_accuracy_pct` | 1,359 low | Low accuracy values correspond to large physical/system discrepancies. |
| `picking.items_missing` | 2,920 high | Rare but plausible missing-item counts up to 3. |
| `delivery.distance_km` | 698 high | Long right tail up to 15 km; not rejected. |
| `workforce.tasks_completed` | 6 low + 31 high | Bounded 25–75; not rejected. |

Charts are in `reports/data_profile/numeric_distributions.png`, `missing_values.png`, and `iqr_outliers.png`.

## 5. Primary keys, foreign keys, join coverage and orphans

### 5.1 Key and join validation

| Relationship | Verified result |
| --- | --- |
| `orders.order_id` unique | Yes, 100,000 unique |
| `picking.order_id` unique | Yes, 25,000 unique |
| `delivery.order_id` unique | Yes, 25,000 unique |
| `inventory.(store_id, sku_id)` unique | Yes, 40,000 unique |
| `inventory.sku_id` alone unique | No; 500 SKUs repeat across stores |
| `workforce.employee_id` unique | No; 2,456 distinct values across 10,000 rows |
| All picking rows map to an order | Yes, 25,000/25,000; 0 orphans |
| All delivery rows map to an order | Yes, 25,000/25,000; 0 orphans |
| Orders with picking record | 25,000/100,000 = 25% |
| Orders with delivery record | 25,000/100,000 = 25% |
| Orders with both picking and delivery | 25,000 |
| Orders with neither | 75,000 |
| Picking without delivery | 0 |
| Delivery without picking | 0 |
| Order stores present in inventory | 100/100 |
| Inventory stores present in orders | 100/100 |
| Order stores present in workforce | 100/100 |
| Workforce stores present in orders | 100/100 |
| `picker_id` matches `employee_id` | 0/25,000 |
| `rider_id` matches `employee_id` | 0/25,000 |

**[INFERRED]** The picking and delivery files represent the same 25,000-order operational subset. The remaining 75,000 orders are order-only records in this dataset, not corrupt or orphaned child records.

**[VERIFIED]** Workforce key conflicts among repeated `employee_id` values:

| Attribute | Repeated IDs with conflicting values |
| --- | ---: |
| `role` | 2,131 of 2,287 |
| `store_id` | 2,282 of 2,287 |
| `shift` | 2,134 of 2,287 |
| `tasks_completed` | 2,269 of 2,287 |
| `tasks_pending` | 2,239 of 2,287 |

**[INFERRED]** `workforce.csv` behaves like repeated observations or a generated sample table, not a clean employee dimension. It must not be used as a unique employee master until the source identity rule is supplied.

A detailed relationship table and ER diagram are in `docs/data/relationships_er.md`.

## 6. Operational timestamp consistency

**[VERIFIED]** In the 25,000 joined order/picking/delivery rows:

| Check | Violations |
| --- | ---: |
| `order_time <= pick_start` | 0 |
| `pick_start <= pick_end` | 0 |
| `pick_end <= assignment_time` | 24,006 (96.024%) |
| `assignment_time <= pickup_time` | 0 |
| `pickup_time <= delivery_time` | 0 |
| `delivery_time == orders.actual_delivery_time` | 25,000 (100%) |

**[VERIFIED]** `delivery_delay_minutes` does not reliably equal the timestamp difference `(actual_delivery_time - promised_time)`: 9,875 of 100,000 rows differ by more than 0.1 minutes, with a maximum absolute difference of 10.87 minutes. Its sign is consistent with the breach label, but its magnitude is not verified as a derivation from the supplied timestamps.

**[VERIFIED]** `orders.actual_delivery_time` is always greater than or equal to `order_time`, and `promised_time` is always greater than or equal to `order_time`.

**[CONFIRM]** The source owner must confirm the intended meaning of `delivery.csv.delivery_time` and the delivery-delay formula. Until then, these fields must be treated as separate unverified operational values rather than interchangeable facts.

## 7. `sla_breached` target investigation

### 7.1 Distribution and label validity

**[VERIFIED]**

| Label | Count | Percentage |
| --- | ---: | ---: |
| 0 — not breached | 10,326 | 10.326% |
| 1 — breached | 89,674 | 89.674% |

- **[VERIFIED]** Values are limited to `{0, 1}`; invalid values: 0.
- **[VERIFIED]** `sla_breached` equals `actual_delivery_time > promised_time` in 100,000/100,000 rows.
- **[VERIFIED]** The breach-to-non-breach imbalance ratio is approximately **8.68:1**.
- **[VERIFIED]** `delivery_delay_minutes > 0` agrees with `sla_breached` in all rows, but the column’s magnitude does not reconcile with the timestamps in 9,875 rows.
- **[INFERRED]** The label is internally consistent with the two order timestamps, but it is highly imbalanced and should not be interpreted as a realistic production base rate.

### 7.2 Status and cancellation effects

| Status | Not breached | Breached | Total | Breach rate |
| --- | ---: | ---: | ---: | ---: |
| `Delivered_Late` | 0 | 87,392 | 87,392 | 100.000% |
| `Delivered_On_Time` | 10,057 | 0 | 10,057 | 0.000% |
| `Cancelled` | 193 | 1,602 | 1,795 | 89.248% |
| `Failed` | 76 | 680 | 756 | 89.947% |

**[VERIFIED]** All 1,795 Cancelled orders and all 756 Failed orders have populated `actual_delivery_time` values. 1,597 Cancelled orders have positive `delivery_delay_minutes`.

**[INFERRED]** Status is effectively an outcome description for delivered orders and is strongly coupled to the target. Cancelled and Failed orders also carry breach labels and delivery timestamps, which is unusual and requires an explicit SLA definition.

**[CONFIRM]** Before any later modelling or KPI work, confirm whether Cancelled and Failed orders are:
1. excluded from the SLA denominator,
2. always treated as breaches,
3. labelled by the same timestamp rule as delivered orders, or
4. placed in a separate exception cohort.

### 7.3 Leakage assessment

| Feature group | Availability timing | Recommendation |
| --- | --- | --- |
| `order_time`, `item_count`, `promised_time`, `store_id` | Available at order placement | Eligible for pre-order SLA prediction. |
| `order_value` | Likely known at placement, but not confirmed | Conditional; confirm business policy. |
| `status`, `actual_delivery_time`, `delivery_delay_minutes` | Outcome / derived from outcome | Exclude from pre-order prediction features. |
| `picking.*` | After order placement | Exclude for pre-order use; may support separate operational-stage models later. |
| `delivery.*` | After order placement | Exclude for pre-order use; may support separate operational-stage models later. |
| `inventory.*` | Snapshot timestamp absent | Conditional; only usable if a point-in-time store snapshot is defined. |
| `workforce.*` | Snapshot timestamp absent and key unstable | Conditional; not usable for resource-level joins until identity and timing are resolved. |

**[INFERRED]** A later SLA-risk model should not be trained from the full row as-is. A strict pre-order feature gate is required to prevent direct target leakage.

## 8. Risks and limitations

| ID | Risk / limitation | Severity | Status |
| --- | --- | --- | --- |
| L-01 | Data is synthetic; no real business impact can be claimed. | High | Controlled by labelling rule. |
| L-02 | No source-system documentation, data-generation code, or business rule specification was supplied. | High | Open — **[CONFIRM]** if exact formulas are needed. |
| L-03 | `workforce.employee_id` is heavily reused with conflicting attributes. | High | Open — no deduplication performed. |
| L-04 | `picker_id` and `rider_id` cannot be linked to `employee_id`. | High | Open — crosswalk required. |
| L-05 | Only 25% of orders have picking/delivery records. | High | Open — treat as coverage gap, not missing cells. |
| L-06 | Operational timestamps conflict: 24,006 pick-end/assignment violations and 25,000 delivery-time mismatches. | High | Open — source definition required. |
| L-07 | `delivery_delay_minutes` magnitude is not reproducible from timestamps. | High | Open — formula required. |
| L-08 | Target is imbalanced at 8.68:1. | Medium | Open for later evaluation design; not a cleaning defect. |
| L-09 | Cancelled/Failed SLA treatment is undefined. | High | Open — **[CONFIRM]**. |
| L-10 | Inventory and workforce snapshots have no timestamp; point-in-time availability is unknown. | Medium | Open — **[CONFIRM]** before feature use. |
| L-11 | Units are partly unspecified; currency and timezone are not documented. | Low | Open — document assumptions before dashboards. |
| L-12 | IQR outliers are descriptive; without domain rules, removing them would fabricate cleanliness. | Medium | Controlled — flag, do not remove. |

## 9. Proposed cleaning rules

**[REC]** No cleaning rule below has been applied. Full rationale and rule IDs are in `docs/data/proposed_cleaning_rules.md`.

| Rule | Proposal |
| --- | --- |
| C-01 | Preserve raw files permanently; create any future curated layer from copies only after approval. |
| C-02 | Fail ingestion if checksums, row counts, schema, null counts, or identifier patterns change unexpectedly. |
| C-03 | Parse timestamps into typed fields while retaining original strings; quarantine unparseable timestamps in future loads. |
| C-04 | Do not treat `workforce.employee_id` as unique; do not deduplicate by picking an arbitrary row. |
| C-05 | Do not join `picker_id` or `rider_id` to `employee_id` without an approved crosswalk. |
| C-06 | Do not impute picking/delivery records for the 75,000 order-only rows. |
| C-07 | Keep `delivery.csv.delivery_time` separate from `orders.actual_delivery_time` until the source definition is confirmed. |
| C-08 | Do not use `delivery_delay_minutes` as a verified derived field; recompute only for validation and exclude it from pre-order features. |
| C-09 | Define an SLA cohort before KPI or model work; segment Cancelled and Failed orders pending confirmation. |
| C-10 | Preserve `sla_breached` as supplied; do not relabel until the SLA definition is approved. |
| C-11 | Document `stock_variance = physical_stock - system_stock` and `accuracy = min(physical/system, 1) * 100`; retain signed variance. |
| C-12 | Treat `orders.item_count` as order size; keep `items_picked` and `items_missing` as operational outcomes. |
| C-13 | Flag outliers for review; do not delete or cap them without domain approval. |
| C-14 | Keep categorical values as-is in the curated layer; encode only at feature stage. |
| C-15 | Label every derived artifact as synthetic demonstration data. |
| C-16 | Apply a leakage gate: only confirmed pre-order fields are eligible for SLA prediction features. |
| C-17 | Do not create synthetic replacement records. |
| C-18 | Record lineage, checksums, rule IDs, and approvals for any future curated output. |

## 10. Outputs and reproducibility

**[VERIFIED]** The audit was executed with Python 3.11.0, pandas 2.3.3, numpy 2.4.6, and matplotlib 3.10.8. No additional dependency was installed.

Reproduce with:

```powershell
python scripts/session1_data_audit.py
```

The script reads only `Datasets/Dummy Data _Phase 03/`. It writes only under `docs/data/` and `reports/data_profile/`, and verifies the previously generated checksum manifest on subsequent runs.

Generated outputs:

| Output | Purpose |
| --- | --- |
| `docs/data/raw_manifest.sha256` | SHA-256 manifest for five CSVs plus README. |
| `reports/data_profile/schema_validation.csv` | Expected vs actual rows/columns. |
| `reports/data_profile/column_profile.csv` | Dtypes, semantic types, nulls, uniqueness and examples. |
| `reports/data_profile/numeric_summary.csv` | Descriptive statistics and IQR outlier counts. |
| `reports/data_profile/categorical_summary.csv` | Categorical value counts. |
| `reports/data_profile/datetime_summary.csv` | Parse failures and timestamp ranges. |
| `reports/data_profile/data_quality_checks.csv` | Pass/fail quality checks and proposed handling. |
| `reports/data_profile/additional_checks.csv` | Identifier patterns, join coverage, workforce conflicts, cancellation checks. |
| `reports/data_profile/relationship_validation.csv` | Foreign-key and coverage checks. |
| `reports/data_profile/sla_*.csv` | Target distribution, status crosstab, label checks, feature availability. |
| `reports/data_profile/*.png` | Numeric, missing-value, target, timestamp and outlier charts. |
| `reports/data_profile/session1_run_log.json` | Run environment, checksums, row counts and output inventory. |

An output index is in `reports/data_profile/README.md`.

## 11. Session 1 closeout

**[VERIFIED]** Completed: SHA-256 checksums, full README verification, schema/type/row-count inspection, missing/duplicate/invalid/outlier analysis, key and join validation, ER modelling, target investigation, leakage assessment, reporting, and proposed cleaning rules.

**[VERIFIED]** Not performed: cleaning, transformation, synthetic replacement, model training, application development, dependency installation, Git initialization, credential configuration, paid API calls, RAG implementation, revised scheduling, or any modification to original datasets.

**Next action:** review this report and the proposed cleaning rules. Wait for separate explicit approval before changing any dataset or beginning implementation.
