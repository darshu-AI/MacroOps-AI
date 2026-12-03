# MacroOps AI — Stage 1 Curated Data Dictionary

**Stage:** 1 — Data Foundation and Curated Analytical Layer  
**Status:** Implemented as non-destructive curated copies. No raw file was changed.  
**Data classification:** Synthetic demonstration data; not real company data. **[README]**  
**Source:** `Datasets/Dummy Data _Phase 03/`  
**Curated output:** `Datasets/processed/`

This dictionary describes the columns added by Stage 1. The original column meanings are documented in `docs/data/data_dictionary.md`. All original columns were copied unchanged and remain in their original order at the start of each curated file.

## Evidence labels

- **[VERIFIED]** — computed directly from source CSVs during Stage 1.
- **[CONFIRM]** — requires a user/source-owner decision.
- **[INFERRED]** — structural interpretation; not a business rule.

---

## Curated file summary

| Curated file | Rows | Original columns | Added columns | Total columns | Key status |
| --- | ---: | ---: | ---: | ---: | --- |
| `orders_curated.csv` | 100,000 | 10 | 14 | 24 | `order_id` unique |
| `inventory_curated.csv` | 40,000 | 7 | 11 | 18 | `(store_id, sku_id)` unique |
| `picking_curated.csv` | 25,000 | 7 | 11 | 18 | `order_id` unique |
| `delivery_curated.csv` | 25,000 | 7 | 14 | 21 | `order_id` unique |
| `workforce_curated.csv` | 10,000 | 6 | 14 | 20 | `employee_id` **not** unique |

Every curated row also contains `source_row_number` and the constant value `SYNTHETIC_DEMONSTRATION_DATA` in `data_classification`.

---

## 1. `orders_curated.csv`

| Added column | Type | Meaning / status |
| --- | --- | --- |
| `order_time_parsed` | datetime string | Parsed representation of `order_time`. Timezone was not assumed. **[VERIFIED]** |
| `promised_time_parsed` | datetime string | Parsed representation of `promised_time`. **[VERIFIED]** |
| `actual_delivery_time_parsed` | datetime string | Parsed representation of `actual_delivery_time`. **[VERIFIED]** |
| `timestamp_parse_ok` | boolean | True when all three order timestamps parsed. 100,000 true. **[VERIFIED]** |
| `timestamp_delay_minutes` | decimal / minutes | Derived only for validation: `actual_delivery_time - promised_time`. Does not overwrite `delivery_delay_minutes`. **[VERIFIED]** |
| `delay_minutes_difference` | decimal / minutes | `delivery_delay_minutes - timestamp_delay_minutes`. **[VERIFIED]** |
| `delay_magnitude_mismatch_gt_0_1min` | boolean | True when absolute delay difference exceeds 0.1 minute. 9,875 true. **[VERIFIED]** |
| `sla_label_matches_timestamp_rule` | boolean | True when supplied `sla_breached` equals `(actual_delivery_time > promised_time)`. 100,000 true. **[VERIFIED]** |
| `sla_status_cohort_provisional` | text | `DELIVERED_STATUS_COHORT_PROVISIONAL` or `EXCEPTION_COHORT_UNRESOLVED`. No SLA rule is decided. **[CONFIRM]** |
| `sla_rule_status` | text | Derived from `sla_label_matches_timestamp_rule`: `SUPPLIED_LABEL_PRESERVED_TIMESTAMP_RULE_MATCH` (97,449), `SUPPLIED_LABEL_PRESERVED_SLA_RULE_UNRESOLVED` for Cancelled/Failed (2,551), or `SUPPLIED_LABEL_CONFLICTS_TIMESTAMP_RULE_REVIEW_REQUIRED` (0). No SLA rule was invented. **[CONFIRM]** |
| `sla_label_preserved` | text | Exact copy of the supplied `sla_breached`. No relabelling was performed. **[VERIFIED]** |
| `ops_record_coverage` | text | `BOTH_PICKING_DELIVERY`, `ORDER_ONLY`, or an explicit unexpected partial-coverage value. 25,000 both; 75,000 order-only. **[VERIFIED]** |
| `source_row_number` | integer | 1-based source row number for lineage. **[VERIFIED]** |
| `data_classification` | text | Constant synthetic-data label. **[README]** |

---

## 2. `inventory_curated.csv`

| Added column | Type | Meaning / status |
| --- | --- | --- |
| `stock_variance_expected` | integer / signed units | `physical_stock - system_stock`. **[VERIFIED]** |
| `stock_variance_matches` | boolean | True when supplied `stock_variance` equals the expected value. 40,000 true. **[VERIFIED]** |
| `inventory_accuracy_pct_expected` | decimal / percent | `min(physical_stock / system_stock, 1) * 100`, rounded to six decimals for readability. **[VERIFIED]** |
| `inventory_accuracy_abs_difference` | decimal / percent | Absolute difference between supplied and expected accuracy. Maximum 0.05. **[VERIFIED]** |
| `inventory_accuracy_matches_rounded_1dp` | boolean | True when supplied accuracy equals the expected formula at one decimal place. 40,000 true. **[VERIFIED]** |
| `stockout_flag_matches_physical_zero` | boolean | True when `stockout = Yes` agrees with `physical_stock = 0`. 40,000 true. **[VERIFIED]** |
| `negative_stock_variance_valid` | boolean | True when signed variance is negative. 19,021 true; this is valid, not an error. **[VERIFIED]** |
| `snapshot_timing_status` | text | Constant `SNAPSHOT_TIMING_UNKNOWN` for all 40,000 rows; B-08 is unresolved. No timestamp was invented. **[CONFIRM]** |
| `snapshot_timestamp_present` | boolean | False for all 40,000 rows; the source has no inventory snapshot timestamp. **[VERIFIED]** |
| `source_row_number` | integer | 1-based source row number. **[VERIFIED]** |
| `data_classification` | text | Constant synthetic-data label. **[README]** |

**Resolution note:** The Session 1 phrase “exactly follows” for inventory accuracy was refined by direct verification. The formula matches all rows at the supplied one-decimal precision; it is not bit-exact float equality. **[VERIFIED]**

---

## 3. `picking_curated.csv`

| Added column | Type | Meaning / status |
| --- | --- | --- |
| `pick_start_parsed` | datetime string | Parsed representation of `pick_start`. **[VERIFIED]** |
| `pick_end_parsed` | datetime string | Parsed representation of `pick_end`. **[VERIFIED]** |
| `timestamp_parse_ok` | boolean | True when both picking timestamps parsed. 25,000 true. **[VERIFIED]** |
| `order_time_le_pick_start` | boolean | True when `order_time <= pick_start`. 25,000 true. **[VERIFIED]** |
| `pick_start_le_pick_end` | boolean | True when `pick_start <= pick_end`. 25,000 true. **[VERIFIED]** |
| `items_total_matches_order_count` | boolean | True when `items_picked + items_missing = orders.item_count`. 25,000 true. **[VERIFIED]** |
| `items_missing_present` | boolean | True when `items_missing > 0`. 2,920 true. **[VERIFIED]** |
| `picker_id_direct_workforce_match` | boolean | True only for a direct `picker_id` to `employee_id` match. 0 true. No join was materialised. **[VERIFIED]** |
| `picker_workforce_link_status` | text | `NO_DIRECT_MATCH_CROSSWALK_REQUIRED` for all rows. **[CONFIRM]** |
| `source_row_number` | integer | 1-based source row number. **[VERIFIED]** |
| `data_classification` | text | Constant synthetic-data label. **[README]** |

---

## 4. `delivery_curated.csv`

| Added column | Type | Meaning / status |
| --- | --- | --- |
| `assignment_time_parsed` | datetime string | Parsed representation of `assignment_time`. **[VERIFIED]** |
| `pickup_time_parsed` | datetime string | Parsed representation of `pickup_time`. **[VERIFIED]** |
| `delivery_time_parsed` | datetime string | Parsed representation of `delivery.csv.delivery_time`. Kept separate from order actual delivery time. **[VERIFIED]** |
| `timestamp_parse_ok` | boolean | True when all three delivery timestamps parsed. 25,000 true. **[VERIFIED]** |
| `pick_end_le_assignment` | boolean | True when `pick_end <= assignment_time`. Only 994 true; 24,006 false. No correction applied. **[CONFIRM]** |
| `assignment_le_pickup` | boolean | True when `assignment_time <= pickup_time`. 25,000 true. **[VERIFIED]** |
| `pickup_le_delivery_time` | boolean | True when `pickup_time <= delivery_time`. 25,000 true. **[VERIFIED]** |
| `delivery_time_equals_order_actual` | boolean | True when `delivery_time` equals `orders.actual_delivery_time`. 0 true. **[CONFIRM]** |
| `delivery_time_mismatch` | boolean | Inverse of the equality flag. 25,000 true. **[CONFIRM]** |
| `delivery_time_authority_unresolved` | boolean | Constant true marker; no timestamp was chosen as authoritative. **[CONFIRM]** |
| `rider_id_direct_workforce_match` | boolean | True only for a direct `rider_id` to `employee_id` match. 0 true. No join was materialised. **[VERIFIED]** |
| `rider_workforce_link_status` | text | `NO_DIRECT_MATCH_CROSSWALK_REQUIRED` for all rows. **[CONFIRM]** |
| `source_row_number` | integer | 1-based source row number. **[VERIFIED]** |
| `data_classification` | text | Constant synthetic-data label. **[README]** |

---

## 5. `workforce_curated.csv`

| Added column | Type | Meaning / status |
| --- | --- | --- |
| `employee_id_occurrences` | integer | Number of rows sharing the row's `employee_id`. Maximum 13. **[VERIFIED]** |
| `employee_id_repeated` | boolean | True when the ID occurs more than once. 9,831 true. **[VERIFIED]** |
| `employee_id_role_conflict` | boolean | True when a repeated ID has multiple role values. **[VERIFIED]** |
| `employee_id_store_id_conflict` | boolean | True when a repeated ID has multiple store values. **[VERIFIED]** |
| `employee_id_shift_conflict` | boolean | True when a repeated ID has multiple shift values. **[VERIFIED]** |
| `employee_id_tasks_completed_conflict` | boolean | True when a repeated ID has multiple completed-task values. **[VERIFIED]** |
| `employee_id_tasks_pending_conflict` | boolean | True when a repeated ID has multiple pending-task values. **[VERIFIED]** |
| `employee_id_any_attribute_conflict` | boolean | True when any tracked attribute conflicts. 9,831 true. **[VERIFIED]** |
| `workforce_identity_status` | text | `UNRESOLVED_DUPLICATE_ID` or `UNIQUE_IN_FILE`. No deduplication was performed. **[CONFIRM]** |
| `picker_rider_link_status` | text | Constant `CROSSWALK_REQUIRED_NO_DIRECT_MATCH`. **[CONFIRM]** |
| `snapshot_timing_status` | text | Constant `SNAPSHOT_TIMING_UNKNOWN` for all 10,000 rows; B-08 is unresolved. No timestamp was invented. **[CONFIRM]** |
| `snapshot_timestamp_present` | boolean | False for all 10,000 rows; the source has no workforce snapshot timestamp. **[VERIFIED]** |
| `source_row_number` | integer | 1-based source row number. **[VERIFIED]** |
| `data_classification` | text | Constant synthetic-data label. **[README]** |

**Snapshot timing note:** B-08 remains unresolved. The two new flags explicitly state that inventory and workforce snapshot timing is unknown; no point-in-time timestamp was inferred. **[CONFIRM]**

---

## Analytical layer

`reports/data/analytics.sqlite` contains:

- `orders_curated`, `inventory_curated`, `picking_curated`, `delivery_curated`, `workforce_curated`
- `stage1_quality_summary`
- `stage1_lineage`

No business KPI table or model feature table was created. All values remain synthetic demonstration data.
