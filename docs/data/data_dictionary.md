# MacroOps AI — Session 1 Data Dictionary

**Session:** 1 — Dataset Audit and Validation  
**Source:** `Datasets/Dummy Data _Phase 03/`  
**Status:** Documentation only. No original data was changed.  
**Data classification:** Synthetic demonstration data; not real company data. **[README]**

Column meanings below are descriptive labels derived from column names and verified values. Where the source did not provide a formal definition, the meaning is marked **[INFERRED]**. All counts, ranges and uniqueness figures are **[VERIFIED]** from the audit outputs.

## Evidence labels

- **[VERIFIED]** — computed from the original CSV files.
- **[README]** — explicitly stated in the dataset README.
- **[INFERRED]** — interpretation from names/values, not an official definition.
- **[CONFIRM]** — requires source-owner confirmation.
- **[REC]** — proposed rule; not applied.

---

## 1. `orders.csv`

**Rows:** 100,000. **Columns:** 10. **Key:** `order_id` is unique. **[VERIFIED]**

| Column | Type / unit | Meaning | Verified observations | Caveats |
| --- | --- | --- | --- | --- |
| `order_id` | text identifier | Unique order identifier. | 100,000 unique; format `ORD-000001`–`ORD-100000`; 0 nulls. | Keep as text; do not parse numerically. |
| `store_id` | text identifier | Fulfillment store identifier. | 100 unique; format `ST###`; 0 nulls. | All stores appear in inventory and workforce. |
| `order_time` | datetime string | Time the order was placed. **[INFERRED]** | 38,986 unique; 2026-09-01 00:00:00 to 2026-09-30 23:59:00; 0 parse failures. | Timezone is not documented. **[CONFIRM]** |
| `item_count` | integer / items | Number of items in the order. **[INFERRED]** | Range 1–17; mean 4.996; 2,091 high IQR outliers. | Treat as authoritative order size for joins. |
| `order_value` | decimal / currency unspecified | Monetary value of the order. **[INFERRED]** | Range 80.00–2,744.18; mean 574.63; 2,005 high IQR outliers. | Currency and rounding policy are undocumented. **[CONFIRM]** |
| `promised_time` | datetime string | SLA deadline communicated to the customer. **[INFERRED]** | 99,982 unique; 2026-09-01 00:21:14 to 2026-10-01 00:36:20; 0 parse failures. | Always greater than or equal to `order_time`. |
| `actual_delivery_time` | datetime string | Recorded delivery completion time. **[INFERRED]** | 100,000 unique; 2026-09-01 00:23:44 to 2026-10-01 00:54:11; 0 parse failures. | Outcome field; direct leakage risk for pre-order prediction. |
| `status` | categorical string | Current order outcome. | 4 values: `Delivered_Late` 87,392; `Delivered_On_Time` 10,057; `Cancelled` 1,795; `Failed` 756. | Outcome field; effectively encodes the target for delivered orders. |
| `sla_breached` | integer / binary | Target flag: 1 = SLA breached, 0 = not breached. **[INFERRED]** | 89,674 ones; 10,326 zeros; values only `{0,1}`. Equals `actual_delivery_time > promised_time` in all rows. | Imbalanced 8.68:1. Cancelled/Failed treatment needs confirmation. |
| `delivery_delay_minutes` | decimal / minutes | Reported delay relative to promise. **[INFERRED]** | Range 0.0–37.3; mean 6.43; 1,257 high IQR outliers. | Sign agrees with label, but magnitude differs from timestamp-derived delay in 9,875 rows by >0.1 min. **[REC]** do not treat as verified derivation. |

---

## 2. `inventory.csv`

**Rows:** 40,000. **Columns:** 7. **Composite key:** `(store_id, sku_id)` is unique. **[VERIFIED]**

| Column | Type / unit | Meaning | Verified observations | Caveats |
| --- | --- | --- | --- | --- |
| `store_id` | text identifier | Store holding the inventory. | 100 unique; format `ST###`; all match order/workforce stores. | Part of composite key; not unique alone. |
| `sku_id` | text identifier | Product/SKU identifier. | 500 unique; format `SKU####`. | Not unique alone; repeats across the 100 stores. **[README]** states SKU identifies products. |
| `system_stock` | integer / units | Stock quantity recorded by the system. **[INFERRED]** | Range 14–62; mean 34.97; 58 low and 166 high IQR outliers. | No snapshot timestamp; point-in-time availability unknown. |
| `physical_stock` | integer / units | Observed physical stock quantity. **[INFERRED]** | Range 0–71; mean 35.01; 19 low and 51 high IQR outliers. | 3 rows have zero physical stock. |
| `stockout` | categorical string | Stockout flag. | `No` 39,997; `Yes` 3. `Yes` matches `physical_stock = 0` in all 3 rows. | Extremely rare class; do not oversample in audit stage. |
| `stock_variance` | integer / signed units | Difference between physical and system stock. **[INFERRED]** | Range -18 to 18; 19,021 negative; equals `physical_stock - system_stock` in all rows. | Negative values are valid signed discrepancies; do not reject them. |
| `inventory_accuracy_pct` | decimal / percent | Inventory accuracy percentage. **[INFERRED]** | Range 0.0–100.0; mean 89.42; 404 unique; 1,359 low IQR outliers. | Verified formula: `min(physical_stock / system_stock, 1) * 100`; 18,985 rows capped at 100. |

---

## 3. `picking.csv`

**Rows:** 25,000. **Columns:** 7. **Key:** `order_id` is unique. **[VERIFIED]**

| Column | Type / unit | Meaning | Verified observations | Caveats |
| --- | --- | --- | --- | --- |
| `order_id` | text identifier | Order being picked. | 25,000 unique; all match `orders.order_id`; format `ORD-######`. | Only 25% of orders have picking records. |
| `picker_id` | text identifier | Picker/resource identifier. **[README]** | 1,200 unique; format `PICK#####`; 0 nulls. | No match to `workforce.employee_id`; crosswalk absent. |
| `pick_start` | datetime string | Start of picking operation. **[INFERRED]** | 18,922 unique; 2026-09-01 00:05:00 to 2026-10-01 00:05:00; 0 parse failures. | After `order_time` in all 25,000 joined rows. |
| `pick_end` | datetime string | End of picking operation. **[INFERRED]** | 25,000 unique; 2026-09-01 00:12:19 to 2026-10-01 00:17:47; 0 parse failures. | After `pick_start` in all joined rows. |
| `items_picked` | integer / items | Number of items successfully picked. **[INFERRED]** | Range 0–17; 16 unique; 168 high IQR outliers. | Differs from `orders.item_count` in 2,920 joined rows. |
| `items_missing` | integer / items | Number of items not found during picking. **[INFERRED]** | Range 0–3; 4 unique; 2,920 high IQR outliers. | `items_picked + items_missing = orders.item_count` in all joined rows. |
| `pick_duration_minutes` | decimal / minutes | Duration of the picking operation. **[INFERRED]** | Range 2.0–33.8; mean 13.03; 156 high IQR outliers. | After-event field; exclude from pre-order features. |

---

## 4. `delivery.csv`

**Rows:** 25,000. **Columns:** 7. **Key:** `order_id` is unique. **[VERIFIED]**

| Column | Type / unit | Meaning | Verified observations | Caveats |
| --- | --- | --- | --- | --- |
| `order_id` | text identifier | Order being delivered. | 25,000 unique; all match `orders.order_id`; same set as picking orders. | Only 25% of orders have delivery records. |
| `rider_id` | text identifier | Rider/resource identifier. **[README]** | 1,800 unique; format `RID#####`; 0 nulls. | No match to `workforce.employee_id`; crosswalk absent. |
| `assignment_time` | datetime string | Time rider was assigned. **[INFERRED]** | 24,896 unique; 2026-09-01 00:07:36 to 2026-10-01 00:11:01; 0 parse failures. | `pick_end > assignment_time` in 24,006 joined rows; timeline rule unconfirmed. |
| `pickup_time` | datetime string | Time order was picked up by rider. **[INFERRED]** | 25,000 unique; 2026-09-01 00:17:35 to 2026-10-01 00:15:08; 0 parse failures. | After `assignment_time` in all joined rows. |
| `delivery_time` | datetime string | Delivery event timestamp in delivery table. **[INFERRED]** | 25,000 unique; 2026-09-01 00:30:08 to 2026-10-01 00:52:42; 0 parse failures. | Does not equal `orders.actual_delivery_time` in any of 25,000 joined rows. **[CONFIRM]** meaning. |
| `distance_km` | decimal / kilometres | Delivery distance. **[INFERRED]** | Range 0.5–15.0; mean 3.51; 698 high IQR outliers. | After-event field; exclude from pre-order features. |
| `assignment_delay_minutes` | decimal / minutes | Delay before assignment. **[INFERRED]** | Range 1.5–21.6; mean 8.17; 70 high IQR outliers. | After-event field; exclude from pre-order features. |

---

## 5. `workforce.csv`

**Rows:** 10,000. **Columns:** 6. **Key status:** `employee_id` is **not unique**. **[VERIFIED]**

| Column | Type / unit | Meaning | Verified observations | Caveats |
| --- | --- | --- | --- | --- |
| `employee_id` | text identifier | Employee/resource identifier. **[README]** | 2,456 distinct values across 10,000 rows; format `EMP#####`; 2,287 IDs repeat; max 13 repeats. | Do not use as a primary key. 9,831 rows involve repeated IDs. |
| `role` | categorical string | Employee role. | Picker 3,380; Store Associate 2,803; Packer 2,020; Rider Coordinator 1,036; Supervisor 761. | 2,131 repeated IDs have conflicting role values. |
| `store_id` | text identifier | Associated store. | 100 unique; all match order/inventory stores. | 2,282 repeated IDs have conflicting store values. |
| `shift` | categorical string | Work shift. | Evening 3,779; Afternoon 2,889; Morning 2,130; Night 1,202. | 2,134 repeated IDs have conflicting shift values. |
| `tasks_completed` | integer / tasks | Completed tasks count. **[INFERRED]** | Range 25–75; mean 48.05; 6 low and 31 high IQR outliers. | 2,269 repeated IDs have conflicting values. No timestamp; not usable as point-in-time workload without confirmation. |
| `tasks_pending` | integer / tasks | Pending tasks count. **[INFERRED]** | Range 0–17; mean 5.98; 10 high IQR outliers. | 2,239 repeated IDs have conflicting values. |

---

## Cross-file notes

1. **[VERIFIED]** All identifiers are text and conform to observed patterns. Keep leading zeros and prefixes intact.
2. **[VERIFIED]** No null values exist in any column.
3. **[VERIFIED]** `picker_id`/`rider_id` namespaces (`PICK#####`, `RID#####`) do not match `employee_id` (`EMP#####`). No direct workforce join is possible.
4. **[VERIFIED]** `inventory.sku_id` is not unique by itself; the grain is one row per store-product.
5. **[INFERRED]** `workforce.csv` likely represents repeated operational observations or generated rows rather than a clean employee dimension. **[CONFIRM]** before any deduplication or join.
6. **[REC]** Any future curated layer should retain original column names and add explicit typed/derived columns rather than silently overwriting raw fields.
