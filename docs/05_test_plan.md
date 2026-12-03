# Test plan

## Scope and environment

The release covers the five P0 workflows and the September 2026 synthetic snapshot. Historical browser and regression evidence comes from the checkpoint, the latest suite result files and the previous UI sprint. The current evaluator ran on Windows with Python 3.12.14. The application setup pins Streamlit 1.53.1 and uses Python 3.11 in its documented environment.

| Check | Procedure | Acceptance | Evidence |
| --- | --- | --- | --- |
| Data integrity | Compare all six raw hashes with the original manifest and compare protected files with the pre-sprint ledger | Exact match | Current sprint |
| Dashboard | Compare pandas and SQLite across all five KPI groups | All reconciliation checks pass | Prior UI and regression |
| SLA and export | Select ST009 and Delivered_Late. Download the filtered CSV. | UI and export both contain 870 matching rows | Prior UI and regression |
| Exceptions | On an isolated authorized database, save a status and note and reload | Same case ID, updated state and unchanged original database | Prior automated write checks and prior UI readback |
| Knowledge Assistant | Ask for the SLA formula and an unavailable approved SOP | Cited definition and honest handling of missing policy | Current offline benchmark. Prior live sample for the formula |
| Operations Copilot | Ask for late orders at ST009 and unsupported active predictions | 870 with D1/S1. Prediction declined. | Current offline benchmark. Prior ST009 live sample |
| Integration | Compare provider mode, citations and length of measured latency | UI reports actual mode and cites returned evidence | Prior browser smoke and recorded 30-case live benchmark |
| Release | Test in authorized deployment and run human UAT | Runtime data readable, resolution persistence verified, participant records captured | Pending independent stakeholder UAT and hosted verification |

Run focused new validation with `python -B -m unittest evaluation.test_runner -v`. Run a single full regression after a product change using `python -B run_suite.py`. The latest 71-test product regression was reused in this documentation sprint. GenAI quality and timing thresholds are in the [evaluation report](06_genai_evaluation_report.md).
