# Stage 2 checkpoint

Verified on 2026-12-03 against the local synthetic snapshot. The operator completed the browser checks. The automated checks below ran independently against the current workspace.

## Automated verification

| Check | Result |
| --- | --- |
| Full suite | 64 passed in 193.076 seconds on Python 3.12.14. Zero failures, errors or skips. Exit code 0. |
| Raw file integrity | Recomputed SHA-256 for orders.csv, inventory.csv, picking.csv, delivery.csv, workforce.csv and README.txt. All six matched the original manifest, and the directory contained exactly those six files. |
| Historical near misses | The enabled medium-severity rule selects unbreached `Delivered_On_Time` orders completed 0 through 60 minutes before the promise, inclusive. A read-only query against curated orders yielded exactly the same 10,057 order IDs as the `sla_near_miss` rows in the SQLite resolution log. |
| Legacy rule | The active configuration and detector output omit `sla_at_risk`. SQLite contains zero rows with that rule label. Compatibility code and stable historical case IDs retain the old spelling to preserve saved resolutions. |
| Snapshot totals | 100,000 orders, 97,449 delivered, 87,392 delivered late, 2,551 cancelled or failed, and 162,900 exception cases across all rules. |

The suite ran from the project root with `python -B -m unittest discover -s tests -p 'test_*.py' -v`. The recorded test environment used pandas 3.0.1, NumPy 2.3.5 and PyYAML 6.0.2. Source evidence is available in the [original manifest](data/raw_manifest.sha256) and [rule configuration](../configs/exceptions.yaml).

## Operator-verified UI

- Home and all three P0 pages loaded. KPI values were readable in the light theme.
- All five pandas–SQLite reconciliation categories passed.
- Filtering to late orders for store ST009 returned 870 orders. The filtered CSV exported successfully.
- Exception resolution status and notes persisted after a browser refresh. The near-miss filter displayed 10,057 matching exceptions.

## Remaining limitations

The snapshot contains terminal order statuses. The provisional 60-minute window captures every on-time delivery here, which limits its ability to distinguish especially close calls. Prospective risk for active orders cannot be assessed from this data.

Only 25,000 orders have both picking and delivery records. Cancelled and failed orders remain outside the provisional SLA denominator. Completion timestamp authority, the delay formula, picking and assignment sequencing, inventory timing, exception thresholds, escalation policy and business-calendar assumptions remain open. See the [business-rule register](02_project_readiness.md).

Git was uninitialized at verification time. This document is the local checkpoint record.
