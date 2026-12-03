"""Constants for the Stage 1 data foundation.

These values are derived from the verified Session 1 audit and from direct
checks against the source CSV files. They are not business rules.
"""

DATA_CLASSIFICATION = "SYNTHETIC_DEMONSTRATION_DATA"
STAGE_NAME = "Stage 1 — Data Foundation and Curated Analytical Layer"

RAW_CSV_FILES = ("orders", "inventory", "picking", "delivery", "workforce")
ALL_RAW_FILES = RAW_CSV_FILES + ("readme",)

EXPECTED_ROWS = {
    "orders": 100_000,
    "inventory": 40_000,
    "picking": 25_000,
    "delivery": 25_000,
    "workforce": 10_000,
}

EXPECTED_COLUMNS = {
    "orders": [
        "order_id",
        "store_id",
        "order_time",
        "item_count",
        "order_value",
        "promised_time",
        "actual_delivery_time",
        "status",
        "sla_breached",
        "delivery_delay_minutes",
    ],
    "inventory": [
        "store_id",
        "sku_id",
        "system_stock",
        "physical_stock",
        "stockout",
        "stock_variance",
        "inventory_accuracy_pct",
    ],
    "picking": [
        "order_id",
        "picker_id",
        "pick_start",
        "pick_end",
        "items_picked",
        "items_missing",
        "pick_duration_minutes",
    ],
    "delivery": [
        "order_id",
        "rider_id",
        "assignment_time",
        "pickup_time",
        "delivery_time",
        "distance_km",
        "assignment_delay_minutes",
    ],
    "workforce": [
        "employee_id",
        "role",
        "store_id",
        "shift",
        "tasks_completed",
        "tasks_pending",
    ],
}

IDENTIFIER_PATTERNS = {
    "orders": {
        "order_id": r"^ORD-\d{6}$",
        "store_id": r"^ST\d{3}$",
    },
    "inventory": {
        "store_id": r"^ST\d{3}$",
        "sku_id": r"^SKU\d{4}$",
    },
    "picking": {
        "order_id": r"^ORD-\d{6}$",
        "picker_id": r"^PICK\d{5}$",
    },
    "delivery": {
        "order_id": r"^ORD-\d{6}$",
        "rider_id": r"^RID\d{5}$",
    },
    "workforce": {
        "employee_id": r"^EMP\d{5}$",
        "store_id": r"^ST\d{3}$",
    },
}

DATETIME_COLUMNS = {
    "orders": ["order_time", "promised_time", "actual_delivery_time"],
    "picking": ["pick_start", "pick_end"],
    "delivery": ["assignment_time", "pickup_time", "delivery_time"],
}

CATEGORICAL_VALUES = {
    "orders": {
        "status": {
            "Delivered_Late",
            "Delivered_On_Time",
            "Cancelled",
            "Failed",
        },
        "sla_breached": {"0", "1"},
    },
    "inventory": {"stockout": {"Yes", "No"}},
    "workforce": {
        "role": {
            "Picker",
            "Store Associate",
            "Packer",
            "Rider Coordinator",
            "Supervisor",
        },
        "shift": {"Morning", "Afternoon", "Evening", "Night"},
    },
}

WORKFORCE_CONFLICT_COLUMNS = (
    "role",
    "store_id",
    "shift",
    "tasks_completed",
    "tasks_pending",
)

EXCEPTION_STATUS_VALUES = ("Cancelled", "Failed")
SNAPSHOT_TIMING_STATUS = "SNAPSHOT_TIMING_UNKNOWN"

STAGE1_RULE_IDS = (
    "C-01",
    "C-02",
    "C-03",
    "C-04",
    "C-05",
    "C-06",
    "C-07",
    "C-08",
    "C-09",
    "C-10",
    "C-11",
    "C-12",
    "C-14",
    "C-15",
    "C-18",
    "C-19",
)

UNRESOLVED_BUSINESS_RULES = (
    "B-01 SLA treatment for Cancelled orders",
    "B-02 SLA treatment for Failed orders",
    "B-03 authoritative delivery completion timestamp",
    "B-04 delivery-delay formula",
    "B-05 pick-end/assignment ordering rule",
    "B-06 workforce identity rule",
    "B-07 picker/rider crosswalk",
    "B-08 inventory/workforce snapshot timing",
    "B-09 exception thresholds and escalation rules",
    "B-10 SOP scope and approval - DEFERRED_OUT_OF_STAGE1_SCOPE; RAG not authorized in Stage 1",
    "B-11 currency, timezone and business calendar",
    "B-12 KPI definitions for business impact",
)
