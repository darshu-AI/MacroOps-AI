# MacroOps AI — Session 1 Relationship and ER Documentation

**Session:** 1 — Dataset Audit and Validation  
**Source:** `Datasets/Dummy Data _Phase 03/`  
**Status:** Documentation only. No joins were materialised and no original data was changed.  
**Data classification:** Synthetic demonstration data; not real company data. **[README]**

## Evidence labels

- **[VERIFIED]** — computed from the original files.
- **[README]** — stated in the dataset README.
- **[INFERRED]** — interpretation from verified evidence.
- **[CONFIRM]** — requires source-owner decision.
- **[REC]** — proposed handling only.

## 1. Entity relationship diagram

```mermaid
erDiagram
    ORDERS {
        string order_id PK
        string store_id FK
        datetime order_time
        int item_count
        float order_value
        datetime promised_time
        datetime actual_delivery_time
        string status
        int sla_breached
        float delivery_delay_minutes
    }

    INVENTORY {
        string store_id PK
        string sku_id PK
        int system_stock
        int physical_stock
        string stockout
        int stock_variance
        float inventory_accuracy_pct
    }

    PICKING {
        string order_id PK
        string picker_id
        datetime pick_start
        datetime pick_end
        int items_picked
        int items_missing
        float pick_duration_minutes
    }

    DELIVERY {
        string order_id PK
        string rider_id
        datetime assignment_time
        datetime pickup_time
        datetime delivery_time
        float distance_km
        float assignment_delay_minutes
    }

    WORKFORCE {
        string employee_id
        string role
        string store_id FK
        string shift
        int tasks_completed
        int tasks_pending
    }

    ORDERS ||--o| PICKING : "0 or 1 picking record"
    ORDERS ||--o| DELIVERY : "0 or 1 delivery record"
    INVENTORY }o--o{ ORDERS : "shared store_id"
    WORKFORCE }o--o{ ORDERS : "shared store_id"
    WORKFORCE }o..o{ PICKING : "picker_id link UNVERIFIED"
    WORKFORCE }o..o{ DELIVERY : "rider_id link UNVERIFIED"
```

**Diagram notes**

- **[VERIFIED]** `order_id` is unique in `orders.csv`, `picking.csv`, and `delivery.csv`.
- **[VERIFIED]** The grain of `inventory.csv` is `(store_id, sku_id)`, not `sku_id` alone.
- **[VERIFIED]** `employee_id` is not unique and is therefore not marked as a primary key in the diagram.
- **[VERIFIED]** The dashed resource links represent claimed semantic associations from the README, but no direct identifier values match.

## 2. Relationship validation

| Relationship | Verified result | Status in machine output | Interpretation |
| --- | --- | --- | --- |
| `orders.order_id -> picking.order_id` | 25,000/25,000 picking rows match orders; 0 picking orphans. Only 25,000/100,000 orders have picking records. | `FAIL` because 75,000 orders lack picking rows. | Coverage gap, not a child orphan defect. **[INFERRED]** |
| `orders.order_id -> delivery.order_id` | 25,000/25,000 delivery rows match orders; 0 delivery orphans. Only 25,000/100,000 orders have delivery records. | `FAIL` because 75,000 orders lack delivery rows. | Coverage gap, not a child orphan defect. **[INFERRED]** |
| `orders.store_id -> inventory.store_id` | 100% both ways; 100 stores. | `PASS` | Store dimension coverage is complete. |
| `orders.store_id -> workforce.store_id` | 100% both ways; 100 stores. | `PASS` | Store coverage is complete, but workforce rows are not uniquely identified. |
| `inventory.sku_id identifies products` | 500 SKUs repeat across stores; composite key `(store_id, sku_id)` is unique. | `PASS` with qualification | README statement is valid at product level, not row-key level. |
| `picker_id -> workforce.employee_id` | 0/25,000 matches. | `FAIL` | `PICK#####` and `EMP#####` are different namespaces. No crosswalk was supplied. |
| `rider_id -> workforce.employee_id` | 0/25,000 matches. | `FAIL` | `RID#####` and `EMP#####` are different namespaces. No crosswalk was supplied. |

## 3. Join coverage

**[VERIFIED]**

| Cohort | Orders |
| --- | ---: |
| Total orders | 100,000 |
| Picking record present | 25,000 |
| Delivery record present | 25,000 |
| Both picking and delivery present | 25,000 |
| Picking without delivery | 0 |
| Delivery without picking | 0 |
| Neither picking nor delivery | 75,000 |

**[INFERRED]** Picking and delivery describe the same 25,000-order subset. This subset is the only one suitable for end-to-end operational timeline analysis. The remaining 75,000 rows are order-only records and must not be treated as having missing cells in the CSV files.

**[REC]** Do not create synthetic picking or delivery rows for the 75,000 order-only records. Preserve the coverage distinction with a flag in any future curated layer.

## 4. Workforce identity issue

**[VERIFIED]**

- 10,000 workforce rows contain 2,456 distinct `employee_id` values.
- 2,287 IDs appear more than once; 9,831 rows are involved in repeated IDs.
- Maximum observed repeats of a single ID: 13.
- Among repeated IDs, conflicting values were found for:
  - `role`: 2,131 IDs
  - `store_id`: 2,282 IDs
  - `shift`: 2,134 IDs
  - `tasks_completed`: 2,269 IDs
  - `tasks_pending`: 2,239 IDs

**[INFERRED]** `workforce.csv` cannot currently serve as a reliable employee dimension. Any join from orders to workforce through `store_id` is many-to-many; any join from picking/delivery to workforce through resource IDs is unsupported.

**[CONFIRM]** Source owner must supply either a unique employee key, a valid crosswalk from picker/rider IDs, or confirmation that workforce rows are repeated observations rather than employee records.

**[REC]** Until resolved, exclude workforce-derived resource attributes from resource-level analytics and from any SLA feature set. Store-level workload aggregates may be considered only after timestamp/snapshot semantics are confirmed.

## 5. Timeline consistency across joined operational rows

**[VERIFIED]** The 25,000 rows with both picking and delivery records were joined on `order_id`.

| Check | Violations | Percentage |
| --- | ---: | ---: |
| `order_time <= pick_start` | 0 | 0% |
| `pick_start <= pick_end` | 0 | 0% |
| `pick_end <= assignment_time` | 24,006 | 96.024% |
| `assignment_time <= pickup_time` | 0 | 0% |
| `pickup_time <= delivery_time` | 0 | 0% |
| `delivery_time == orders.actual_delivery_time` | 25,000 | 100% |

**[CONFIRM]** Confirm whether rider assignment can occur before picking ends, whether `delivery.csv.delivery_time` is a different event from order delivery completion, and which timestamp defines the SLA outcome.

**[REC]** Do not enforce a pick-end-before-assignment rule in a curated layer until confirmed. Do not overwrite `orders.actual_delivery_time` with `delivery.csv.delivery_time`.

## 6. Summary

**[VERIFIED]** The dataset is relationally usable at the order level and store level. It is not currently reliable at the individual workforce-resource level, and only a quarter of orders have operational journey records. The most important unresolved items are the workforce identity rule, picker/rider crosswalk, operational timeline semantics, and Cancelled/Failed SLA treatment.
