# MacroOps AI — Proposed Data Cleaning and Curation Rules

**Session:** 1 — Dataset Audit and Validation  
**Status:** Proposed only. **No rule in this document has been applied.**  
**Raw data:** `Datasets/Dummy Data _Phase 03/` must remain read-only until separate explicit approval.  
**Data classification:** Synthetic demonstration data; not real company data. **[README]**

These rules are recommendations for a future curated/analytics layer. They are derived from verified Session 1 findings. They do not authorize cleaning, transformation, imputation, relabelling, modelling, or application development.

## Evidence labels

- **[VERIFIED]** — finding computed from the original files.
- **[INFERRED]** — interpretation used as rationale.
- **[CONFIRM]** — source/user decision required before applying the rule.
- **[REC]** — proposed rule; not applied.
- **[PDF]** — official Phase 03 requirement context.

---

## C-01 — Preserve raw files and create a separate curated layer

- **[REC]** Never edit the five original CSV files. Any future cleaned output must be a new file in a separate curated directory.
- **[VERIFIED]** Original checksums were recorded in `docs/data/raw_manifest.sha256` and verified after the audit.
- **Rationale:** Preserves lineage and allows every future transformation to be audited. **[INFERRED]**
- **Approval required:** Yes, before any curated files are created.

## C-02 — Ingestion preflight gates

- **[REC]** Before any future load, verify:
  - SHA-256 checksums against the manifest;
  - exact row counts of 100,000 / 40,000 / 25,000 / 25,000 / 10,000;
  - exact expected column names and order;
  - zero unexpected columns;
  - identifier pattern conformance;
  - expected null count of zero.
- **[VERIFIED]** All checks currently pass.
- **Rationale:** Prevents silently analysing a changed or truncated source. **[INFERRED]**

## C-03 — Typed timestamp handling

- **[REC]** Parse all timestamp columns into typed datetime fields in the curated layer while retaining the original string columns.
- **[REC]** If future files contain unparseable timestamps, quarantine affected rows and report them; do not silently drop or coerce them to arbitrary dates.
- **[VERIFIED]** All current timestamps parse successfully; timezone is not documented.
- **[CONFIRM]** Timezone and source-system timestamp semantics.

## C-04 — Do not treat `employee_id` as unique

- **[REC]** Do not deduplicate `workforce.csv` on `employee_id`.
- **[REC]** Do not select an arbitrary first/last row for a repeated ID.
- **[VERIFIED]** 2,287 IDs repeat across 9,831 rows; conflicting role/store/shift/task values are widespread.
- **Rationale:** Arbitrary deduplication would fabricate a false employee master. **[INFERRED]**
- **[CONFIRM]** Whether repeated rows are observations or duplicates.

## C-05 — Require a crosswalk for picker/rider linkage

- **[REC]** Do not join `picking.picker_id` or `delivery.rider_id` to `workforce.employee_id`.
- **[VERIFIED]** Direct matches are 0/25,000 for both relationships; ID formats differ.
- **[CONFIRM]** Provide a crosswalk or confirm that resource IDs are independent namespaces.
- **Rationale:** A guessed mapping would create false workforce attribution. **[INFERRED]**

## C-06 — Preserve order coverage gaps

- **[REC]** Do not impute picking or delivery rows for the 75,000 orders without operational records.
- **[VERIFIED]** 25,000 orders have both records; 75,000 have neither; no partial cases exist.
- **Rationale:** Missing operational records are a dataset coverage characteristic, not null cells to fill. **[INFERRED]**
- **[REC]** Add a derived coverage flag in a curated layer only after approval.

## C-07 — Keep delivery timestamps separate

- **[REC]** Keep `delivery.csv.delivery_time` as a distinct column. Do not overwrite `orders.actual_delivery_time` with it.
- **[VERIFIED]** The two timestamps differ in all 25,000 joined rows.
- **[CONFIRM]** Which timestamp is authoritative for SLA completion and what event `delivery_time` represents.
- **Rationale:** The fields may describe different lifecycle events. **[INFERRED]**

## C-08 — Do not trust `delivery_delay_minutes` magnitude

- **[REC]** Do not use `delivery_delay_minutes` as a verified derived field in curated analytics.
- **[REC]** If needed, compute a separate validation column from `actual_delivery_time - promised_time` and document both columns.
- **[VERIFIED]** Its sign agrees with `sla_breached`, but 9,875 rows differ from the timestamp-derived delay by more than 0.1 minutes; maximum absolute difference is 10.87 minutes.
- **[REC]** Exclude this field from any pre-order prediction feature set.

## C-09 — Define the SLA cohort before KPI or model work

- **[REC]** Do not decide silently how to treat Cancelled and Failed orders.
- **[VERIFIED]** Cancelled: 1,795 orders, 1,602 breached; Failed: 756 orders, 680 breached. All have populated delivery timestamps.
- **[CONFIRM]** Whether Cancelled/Failed orders are excluded, always breached, timestamp-labelled, or segmented as exceptions.
- **[REC]** Until confirmed, report them as a separate cohort and exclude them from headline delivered-order SLA KPIs.

## C-10 — Preserve the supplied target

- **[REC]** Do not relabel `sla_breached` during cleaning.
- **[VERIFIED]** It is binary and equals `actual_delivery_time > promised_time` in all 100,000 rows.
- **[VERIFIED]** Class balance is 89,674 vs 10,326 (8.68:1).
- **[REC]** If modelling is later approved, use stratified evaluation and document the synthetic base rate; do not rebalance the raw data.

## C-11 — Document inventory formulas and retain signed variance

- **[REC]** Document `stock_variance = physical_stock - system_stock`.
- **[REC]** Do not reject negative `stock_variance`; retain the sign.
- **[REC]** Document `inventory_accuracy_pct = min(physical_stock / system_stock, 1) * 100`.
- **[VERIFIED]** Both formulas match all 40,000 rows. Negative variance occurs in 19,021 rows and is expected.
- **[REC]** Use `physical_stock = 0` as the computable stockout condition while preserving the supplied `stockout` label for comparison.
- **[VERIFIED]** `stockout = Yes` occurs in 3 rows and matches zero physical stock.

## C-12 — Preserve picking outcome semantics

- **[REC]** Treat `orders.item_count` as the authoritative order size for order-level analysis.
- **[REC]** Keep `items_picked` and `items_missing` as operational outcomes; do not overwrite either one.
- **[VERIFIED]** `items_picked + items_missing = item_count` in all 25,000 joined rows; `items_picked` alone differs from `item_count` in 2,920 rows.
- **Rationale:** Missing items explain the difference; replacing values would erase an operational exception signal. **[INFERRED]**

## C-13 — Flag outliers; do not delete or cap them

- **[REC]** Add outlier flags in a curated layer if needed; do not remove rows or winsorise values without domain approval.
- **[VERIFIED]** IQR outlier counts are documented in `reports/data_profile/numeric_summary.csv` and `iqr_outliers.png`.
- **[CONFIRM]** Business thresholds for acceptable basket value, distance, duration, or stock variance.
- **Rationale:** Synthetic data contains deliberate extremes; deleting them would reduce validity. **[INFERRED]**

## C-14 — Preserve categorical labels

- **[REC]** Do not rename or merge status, stockout, role, or shift values during cleaning.
- **[REC]** Encode categorical fields only at the feature stage, with documented mappings.
- **[VERIFIED]** All observed categorical values are valid and closed within this dataset.

## C-15 — Label every derived artifact as synthetic

- **[REC]** Add a visible synthetic-data notice to every curated table, notebook, dashboard, report, and evaluation artifact.
- **[README]** The README explicitly states that all data is synthetic and must not be treated as real company data.
- **[PDF]** The official Phase 03 submission expects business analytics, AI/GenAI, testing, evaluation and business-impact discussion; synthetic results must be framed as demonstration outcomes, not real operational impact.

## C-16 — Apply a leakage gate for future SLA work

- **[REC]** Eligible pre-order fields: `order_time`, `item_count`, `promised_time`, `store_id`.
- **[REC]** Conditional field: `order_value` pending confirmation of availability at order placement.
- **[REC]** Exclude: `status`, `actual_delivery_time`, `delivery_delay_minutes`, all `picking.*`, all `delivery.*`.
- **[REC]** Conditional inventory/workforce fields only after point-in-time snapshot and identity semantics are confirmed.
- **[INFERRED]** Without this gate, later evaluation would be inflated by direct target leakage.

## C-17 — No synthetic replacement records

- **[REC]** Do not generate replacement rows for missing picking/delivery data, workforce conflicts, outliers, or class imbalance.
- **[VERIFIED]** The supplied dataset is already synthetic; adding invented records would compound the problem.
- **Rationale:** The user explicitly prohibited synthetic replacement records in Session 1, and this restriction should remain until separately approved. **[INFERRED]**

## C-18 — Record lineage and approvals

- **[REC]** Every future curated output must record:
  - source checksums;
  - script/commit or version identifier;
  - rule IDs applied;
  - row counts before/after;
  - exceptions quarantined;
  - user/source-owner approvals;
  - synthetic-data classification.
- **[VERIFIED]** The audit run log already records checksums, row counts, environment versions, and outputs in `reports/data_profile/session1_run_log.json`.

---

## Approval status

| Item | Status |
| --- | --- |
| Cleaning rules C-01 to C-18 | Proposed only; none applied. |
| Dataset changes | Not authorised. |
| Crosswalk / source definitions | **[CONFIRM]** required for workforce, timestamps, formulas, and SLA cohort. |
| Model training or application development | Not authorised. |
| RAG implementation | Deferred. |
| Revised project schedule | Not created. |

**Next action:** review these proposed rules. Provide separate explicit approval before any rule is applied or any implementation work begins.
