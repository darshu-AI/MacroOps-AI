# MacroOps AI — Stage 1 Lineage Documentation

**Stage:** 1 — Data Foundation and Curated Analytical Layer  
**Status:** Implemented. Stage 2 is not started.  
**Data classification:** Synthetic demonstration data; not real company data. **[README]**

This document records how Stage 1 curated artifacts were produced. The authoritative machine-readable lineage record is `reports/stage1/transform_log.json`.

## 1. Approval and scope

| Item | Record |
| --- | --- |
| Stage 1 approval | Explicitly approved by the user. |
| Approved scope | Data foundation and curated analytical layer only. |
| Stage 2 status | Not approved. Dashboard, SLA Monitoring and Exception Management were not started. |
| Raw dataset policy | Read-only. Original files were never written. |
| Model / RAG / credential / deployment | Not performed. |

## 2. Source artifacts

| File | SHA-256 at preflight | Post-build verification |
| --- | --- | --- |
| `orders.csv` | `062d3bd398745301ee9cda59d2e6b156f8ff37715f4644c41c50e14f163dfb5b` | MATCH |
| `inventory.csv` | `718d07e1b0a99de197c1d5ea36fa369a2ba89d3bdd433ab5d4ef3fcdd73b015e` | MATCH |
| `picking.csv` | `650944cb3b08774a80f7e22b66bfd2fa816ed36b62e0290d96534581b9c57a55` | MATCH |
| `delivery.csv` | `f4c19c0f846e79a14fbff23e29fb313bf0ee2cf5f0529feeb1220b00ed4271e3` | MATCH |
| `workforce.csv` | `8b65f6091eec1208f3f35fac345904b3996ef8b4872382be3aeb3ce01115c813` | MATCH |
| `README.txt` | `ce38494699038ca440d40217c6bc74ccf97097d09be32098da9b6d8e2cb370de` | MATCH |

Source row counts: 100,000 / 40,000 / 25,000 / 25,000 / 10,000. Total: **200,000 rows**.

## 3. Transformation sequence

1. `scripts/validate_raw_data.py` verified checksums, schemas, row counts, empty cells, identifier patterns, categorical domains and timestamp parseability. Result: **PASS**.
2. `scripts/build_curated_data.py` read raw CSVs as text, copied every original column unchanged, and appended typed/derived columns and quality flags.
3. Curated CSVs were written to `Datasets/processed/`.
4. `reports/data/analytics.sqlite` was created with five curated tables plus Stage 1 quality and lineage tables.
5. Checksums were rechecked after the build. Result: **PASS**.
6. `scripts/validate_curated_data.py` compared curated outputs with raw files. Result: **PASS**.
7. Stdlib `unittest` tests were run. Result: **33 tests, OK**.

No source row was removed, deduplicated, imputed, relabelled or supplemented.

## 4. Rules applied

| Rule | Stage 1 implementation |
| --- | --- |
| C-01 | Raw files preserved; curated files written to a separate directory. |
| C-02 | Preflight gates executed before build and checksums rechecked after build. |
| C-03 | `_parsed` timestamp columns appended; original strings retained; no timezone assumed. |
| C-04 | Workforce `employee_id` not deduplicated; repeated IDs flagged. |
| C-05 | No picker/rider to workforce join materialised; zero direct matches flagged. |
| C-06 | Operational coverage flagged; no rows imputed. |
| C-07 | Delivery timestamp kept separate from order actual delivery timestamp. |
| C-08 | Supplied delay preserved; timestamp-derived delay and difference appended. |
| C-09 | Cancelled/Failed orders placed in an unresolved exception cohort; no SLA rule assumed. |
| C-10 | Supplied `sla_breached` preserved exactly. |
| C-11 | Inventory formulas validated; accuracy checked at supplied one-decimal precision. |
| C-12 | Picking outcome fields preserved; item reconciliation flag appended. |
| C-14 | Categorical labels preserved without encoding or renaming. |
| C-15 | Every curated row carries `SYNTHETIC_DEMONSTRATION_DATA`. |
| C-18 | Checksums, rule IDs, row counts, output hashes and unresolved rules recorded. |
| C-19 | Inventory/workforce snapshot timing explicitly marked unknown; no timestamp was invented. |

Not applied: C-13 outlier capping/removal, C-16 feature leakage gate, C-17 synthetic replacement records.

### Unresolved business-rule register

The authoritative record remains `reports/stage1/transform_log.json`. It now includes B-01 to B-12. B-10 is explicitly recorded as `DEFERRED_OUT_OF_STAGE1_SCOPE`; RAG/SOP work was not authorized in Stage 1. B-08 remains unresolved and is represented by explicit `snapshot_timing_status` and `snapshot_timestamp_present` flags in inventory and workforce, without inventing timestamps.

## 5. Direct contradiction resolutions

| Topic | Direct verification result |
| --- | --- |
| Workforce duplicate counts | 7,544 rows beyond first occurrence; 9,831 rows involved in repeated IDs; 2,287 repeated ID values. Both Session 1 figures are correct for different measures. |
| `delivery_time` equality | 0 equal values; 25,000 mismatches in 25,000 joined rows. The Session 1 table heading should be read as mismatch violations. |
| Full-row vs employee ID duplicates | 0 full-row duplicates in every file; workforce `employee_id` still repeats with conflicting attributes. |
| Inventory accuracy formula | 40,000/40,000 match at one decimal place; maximum pre-rounding difference 0.05. |
| Delay sign agreement | 99,734 rows have strict positive-delay/label agreement; 266 breached rows have delay 0.0; no negative delays and no not-breached row with positive delay. |

Evidence: `reports/stage1/contradiction_resolution.json` and `reports/stage1/contradiction_resolution.md`.

## 6. Outputs

| Output | Purpose |
| --- | --- |
| `Datasets/processed/*_curated.csv` | Curated copies with appended typed columns and flags. |
| `reports/data/analytics.sqlite` | Local analytical tables derived from curated copies. |
| `reports/stage1/raw_preflight.json` / `.md` | Raw integrity evidence. |
| `reports/stage1/transform_log.json` | Authoritative lineage record. |
| `reports/stage1/curated_summary.json` | Row counts, added columns and flag counts. |
| `reports/stage1/relationship_validation.json` | Direct relationship checks. |
| `reports/stage1/direct_checks.json` | Coverage, identity, timeline, delay, accuracy and status checks. |
| `reports/stage1/contradiction_resolution.json` / `.md` | Direct source verification of apparent contradictions. |
| `reports/stage1/curated_validation.json` / `.md` | Post-build validation evidence. |
| `reports/stage1/validation_results.txt` | Validator console output. |
| `reports/stage1/test_results.txt` | Unittest console output. |

## 7. Reproduction

```powershell
python scripts/validate_raw_data.py
python scripts/build_curated_data.py
python scripts/validate_curated_data.py
python -m unittest discover -s tests -v
```

These commands read only from `Datasets/Dummy Data _Phase 03/` and write only to `Datasets/processed/`, `docs/data/`, `reports/data/` and `reports/stage1/`.
