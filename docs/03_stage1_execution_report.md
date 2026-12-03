# MacroOps AI — Stage 1 Execution Report

**Project:** MacroOps AI – GenAI-Powered Fulfillment & Last-Mile Operations Intelligence Platform  
**Organisation:** MacroEdtech  
**Phase:** Phase 03 – GenAI Research  
**Stage:** Stage 1 — Data Foundation and Curated Analytical Layer  
**Prepared:** 2026-12-01  
**Status:** Stage 1 complete. **STOPPED. Stage 2 not started.**  
**Data classification:** Synthetic demonstration data; not real company data. **[README]**

This report fulfils the mandatory Stage 1 checkpoint. No dashboard, Order SLA Monitoring module, Exception Management module, model training, RAG implementation, credential setup, paid API call, deployment, Git initialization or dependency installation was performed. Stage 2 requires separate explicit approval.

**Corrective-stage note:** A separate, explicitly approved corrective stage updated five high-priority review findings. This report reflects those corrections. See `docs/03b_stage1_corrective_report.md` for the authoritative correction record.

## Evidence labels

- **[VERIFIED]** — computed directly from source CSVs or generated outputs.
- **[README]** — stated in the dataset README.
- **[CONFIRM]** — requires user/source-owner decision.
- **[INFERRED]** — structural interpretation, not a business rule.

---

## 1. Files created or modified

### 1.1 Created: configuration and foundation code

```text
configs/paths.yaml
src/macroops/__init__.py
src/macroops/constants.py
src/macroops/config.py
src/macroops/paths.py
src/macroops/logging.py
src/macroops/data/__init__.py
src/macroops/data/schema.py
src/macroops/data/preflight.py
src/macroops/data/coverage.py
src/macroops/data/relationships.py
src/macroops/data/curation.py
```

### 1.2 Created: executable Stage 1 scripts

```text
scripts/validate_raw_data.py
scripts/build_curated_data.py
scripts/validate_curated_data.py
```

### 1.3 Created: tests

```text
tests/test_preflight.py
tests/test_curation.py
tests/test_relationships.py
tests/test_lineage.py
```

### 1.4 Created: curated data and analytical layer

```text
Datasets/processed/orders_curated.csv
Datasets/processed/inventory_curated.csv
Datasets/processed/picking_curated.csv
Datasets/processed/delivery_curated.csv
Datasets/processed/workforce_curated.csv
reports/data/analytics.sqlite
```

### 1.5 Created: Stage 1 evidence and documentation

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
docs/data/curated_data_dictionary.md
docs/data/stage1_lineage.md
docs/03_stage1_execution_report.md
```

### 1.6 Modified existing files

**[VERIFIED]** None. Session 0, Session 1 and Session 2 documents were not altered. No file inside `Datasets/Dummy Data _Phase 03/` was modified.

---

## 2. Curated dataset schemas and row counts

All original columns were copied unchanged and remain first in each curated file. Added columns are appended. No row was removed, deduplicated, imputed, capped or relabelled. **[VERIFIED]**

| Curated file | Rows | Original columns | Added columns | Total columns | Key status |
| --- | ---: | ---: | ---: | ---: | --- |
| `orders_curated.csv` | 100,000 | 10 | 14 | 24 | `order_id` unique |
| `inventory_curated.csv` | 40,000 | 7 | 11 | 18 | `(store_id, sku_id)` unique |
| `picking_curated.csv` | 25,000 | 7 | 11 | 18 | `order_id` unique |
| `delivery_curated.csv` | 25,000 | 7 | 14 | 21 | `order_id` unique |
| `workforce_curated.csv` | 10,000 | 6 | 14 | 20 | `employee_id` not unique |

Total curated rows: **200,000**. Every curated row contains `source_row_number` and `data_classification = SYNTHETIC_DEMONSTRATION_DATA`. **[VERIFIED]**

### 2.1 Added column groups

| Dataset | Added column groups |
| --- | --- |
| `orders` | Parsed timestamps, `timestamp_parse_ok`, timestamp-derived delay, supplied-vs-derived delay difference, mismatch flag, SLA label validation, provisional status cohort, unresolved SLA-rule marker, preserved label copy, operational coverage, lineage and classification. |
| `inventory` | Expected variance, variance match, expected accuracy, accuracy difference, one-decimal accuracy match, stockout consistency, signed-variance validity, snapshot-timing status, lineage and classification. |
| `picking` | Parsed timestamps, timestamp ordering flags, item reconciliation, missing-item flag, picker direct-match flag, workforce link status, lineage and classification. |
| `delivery` | Parsed timestamps, operational timeline flags, delivery-time equality/mismatch flags, unresolved timestamp-authority marker, rider direct-match flag, workforce link status, lineage and classification. |
| `workforce` | ID occurrence count, repeated-ID flag, per-attribute conflict flags, any-conflict flag, identity status, crosswalk status, snapshot-timing status, lineage and classification. |

Full column definitions are in `docs/data/curated_data_dictionary.md`.

### 2.2 SQLite analytical layer

`reports/data/analytics.sqlite` contains seven tables: **[VERIFIED]**

| Table | Rows |
| --- | ---: |
| `orders_curated` | 100,000 |
| `inventory_curated` | 40,000 |
| `picking_curated` | 25,000 |
| `delivery_curated` | 25,000 |
| `workforce_curated` | 10,000 |
| `stage1_quality_summary` | 28 |
| `stage1_lineage` | 14 |

No KPI, model-feature or business-impact table was created.

---

## 3. Raw dataset checksum verification

**[VERIFIED]** Preflight and post-build verification both matched `docs/data/raw_manifest.sha256`. No unexpected raw file was found.

| File | SHA-256 | Status |
| --- | --- | --- |
| `orders.csv` | `062d3bd398745301ee9cda59d2e6b156f8ff37715f4644c41c50e14f163dfb5b` | MATCH |
| `inventory.csv` | `718d07e1b0a99de197c1d5ea36fa369a2ba89d3bdd433ab5d4ef3fcdd73b015e` | MATCH |
| `picking.csv` | `650944cb3b08774a80f7e22b66bfd2fa816ed36b62e0290d96534581b9c57a55` | MATCH |
| `delivery.csv` | `f4c19c0f846e79a14fbff23e29fb313bf0ee2cf5f0529feeb1220b00ed4271e3` | MATCH |
| `workforce.csv` | `8b65f6091eec1208f3f35fac345904b3996ef8b4872382be3aeb3ce01115c813` | MATCH |
| `README.txt` | `ce38494699038ca440d40217c6bc74ccf97097d09be32098da9b6d8e2cb370de` | MATCH |

---

## 4. Validation and test results

| Check | Command / artifact | Result |
| --- | --- | --- |
| Raw preflight | `python scripts/validate_raw_data.py` | **PASS** |
| Curated build | `python scripts/build_curated_data.py` | `STAGE1_BUILD_COMPLETE` |
| Post-build raw checksums | `transform_log.json` | **PASS** |
| Curated validation | `python scripts/validate_curated_data.py` | **PASS** |
| Unit tests | `python -m unittest discover -s tests -v` | **33 tests, OK** |
| Raw schema row/column match | `raw_preflight.json` | 5/5 files PASS |
| Empty cells | `raw_preflight.json` | 0 |
| Timestamp parse failures | `raw_preflight.json` | 0 |
| Identifier/categorical violations | `raw_preflight.json` | 0 |
| Full-row duplicates | `raw_preflight.json` | 0 in all files |
| Original columns unchanged | `curated_validation.json` | 5/5 PASS |
| Synthetic label on every row | `curated_validation.json` | 5/5 PASS |
| Curated output hashes | `test_lineage.py` | MATCH |

Stdlib `unittest` was used because `pytest` is not installed and dependency installation was not approved. No dependency was installed.

Evidence files: `reports/stage1/validation_results.txt`, `reports/stage1/test_results.txt`, `reports/stage1/curated_validation.md`.

---

## 5. Resolved data-quality issues

These items were resolved by direct verification against the source CSVs, not by changing data. **[VERIFIED]**

| Topic | Resolution |
| --- | --- |
| Workforce duplicate counts | 7,544 = rows beyond first occurrence per ID; 9,831 = all rows with a repeated ID; 2,287 = repeated ID values. All figures are correct for different measures. |
| `delivery_time` comparison | 0 equal values and 25,000 mismatches in 25,000 joined rows. The Session 1 table row was under a “Violations” heading; it describes mismatch violations. |
| Full-row vs key duplicates | 0 full-row duplicates in every file. Workforce rows reuse `employee_id` while differing in other attributes, so both facts coexist. |
| Inventory accuracy formula | `min(physical_stock / system_stock, 1) * 100` matches all 40,000 rows at the supplied one-decimal precision. Maximum pre-rounding difference is 0.05. |
| Delay sign agreement | No negative supplied delays and no not-breached row with positive delay; however, 266 breached rows have delay 0.0. Strict positive-delay agreement is 99,734/100,000. |
| SLA label consistency | `sla_breached` equals `actual_delivery_time > promised_time` in 100,000/100,000 rows. The supplied label was preserved. |
| Operational coverage | 25,000 orders have both picking and delivery records; 75,000 have neither; 0 have only one. No orphans were found. |
| Workforce linkage | `picker_id` and `rider_id` have 0 direct matches to `employee_id`. No crosswalk was inferred. |

Full evidence: `reports/stage1/contradiction_resolution.md` and `reports/stage1/direct_checks.json`.

---

## 6. Unresolved data-quality issues and outstanding decisions

No unresolved issue was silently corrected. All are preserved as flags and documented. **[CONFIRM]**

| ID | Unresolved issue | Verified evidence | Decision required | Impact |
| --- | --- | --- | --- | --- |
| B-01 | SLA treatment for Cancelled orders | 1,795 total; 1,602 labelled breached; 193 not breached; all have delivery timestamps. | Exclude, always breach, timestamp-label, or separate exception cohort. | Blocks authoritative SLA KPI denominator. |
| B-02 | SLA treatment for Failed orders | 756 total; 680 labelled breached; 76 not breached; all have delivery timestamps. | Same options as B-01. | Blocks SLA KPI and exception classification. |
| B-03 | Authoritative delivery timestamp | `delivery.csv.delivery_time` differs from `orders.actual_delivery_time` in 25,000/25,000 joined rows. | Which field defines SLA completion? | Blocks timeline and SLA logic. |
| B-04 | Delivery-delay formula | Supplied delay differs from timestamp-derived delay by more than 0.1 minute in 9,875 rows. Max difference 10.8695 minutes. | Define authoritative formula. | Blocks delay KPI and alert thresholds. |
| B-05 | Pick/assignment ordering | `pick_end > assignment_time` in 24,006/25,000 rows. | Can assignment precede pick end? | Blocks workflow validation. |
| B-06 | Workforce identity | 2,456 distinct IDs; 2,287 repeated IDs; 9,831 rows involved; widespread attribute conflicts. | Unique key or observation-log rule. | Blocks resource-level analytics. |
| B-07 | Picker/rider crosswalk | 0 direct matches for both ID namespaces. | Supply crosswalk or confirm separate namespaces. | Blocks workforce attribution. |
| B-08 | Snapshot timing | No inventory or workforce timestamp; both datasets now carry explicit `SNAPSHOT_TIMING_UNKNOWN` flags. | Define point-in-time semantics. | Blocks point-in-time analytics. |
| B-09 | Exception thresholds | No approved rules beyond the PDF's 10-unit UAT example. | Define severities, escalation and resolution states. | Blocks Exception Management rules. |
| B-10 | SOP scope and approval | No approved SOP documents in scope; RAG was not authorized in Stage 1. `DEFERRED_OUT_OF_STAGE1_SCOPE`. | Supply and approve an SOP corpus before RAG work. | Blocks the RAG Assistant. |
| B-11 | Currency and timezone | Not documented. | Confirm units and timezone. | Affects formatting and date grouping. |
| B-12 | KPI definitions | Metrics named in PDF; formulas and baselines not supplied. | Confirm formulas and simulation policy. | Blocks business-impact reporting. |

The combined Cancelled/Failed exception cohort is **2,551 orders**, of which **2,282** carry the supplied breached label. These are segmented as `EXCEPTION_COHORT_UNRESOLVED`; no SLA rule was assumed. **[VERIFIED]**

---

## 7. Implementation limitations

1. **Stage 2 not started:** no Operations Dashboard, Order SLA Monitoring or Exception Management code exists. **[VERIFIED]**
2. **No KPIs calculated:** all reported numbers are structural validation counts, not business metrics. **[VERIFIED]**
3. **No cleaning:** raw values remain unchanged; curated columns are additive flags only. **[VERIFIED]**
4. **No SLA decision:** Cancelled/Failed treatment remains unresolved and explicitly marked. **[CONFIRM]**
5. **No timestamp authority:** both delivery timestamps are preserved separately. **[CONFIRM]**
6. **No workforce master:** repeated IDs were not deduplicated. **[CONFIRM]**
7. **No crosswalk:** picker/rider identity linkage remains unsupported. **[CONFIRM]**
8. **No RAG or model work:** no SOP corpus, embedding, vector index, feature set, training run or evaluation metric was created. **[VERIFIED]**
9. **No external services:** no credential, paid API, LLM call, network deployment or public URL was used. **[VERIFIED]**
10. **No repository or dependency changes:** Git was not initialized and no package was installed. **[VERIFIED]**
11. **Synthetic only:** all artifacts must be presented as synthetic demonstration outputs. **[README]**

---

## 8. Stage 1 closeout

**[VERIFIED]** Stage 1 is complete within the approved scope. The data foundation and curated analytical layer exist, are reproducible, and pass validation and tests. Original raw data remains byte-identical.

**Mandatory STOP applied.** I am waiting for explicit approval before beginning Stage 2: Operations Dashboard, Order SLA Monitoring and Exception Management.
