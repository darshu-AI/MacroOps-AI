# MacroOps AI user guide

Follow the [README setup](../README.md) from the project root and provide the authorized SQLite snapshot. Open `http://127.0.0.1:8501` after Streamlit starts.

| Destination | Use |
| --- | --- |
| Overview | Read scope, dataset coverage and headline KPIs |
| Operations Command Center | Explore status and delay charts, picking and inventory summaries, and reconciliation |
| Order & SLA Intelligence | Select stores, statuses, cohort, label and inclusive dates. Export all matching rows using the CSV button. |
| Exception Resolution | Search by case, order, store or entity ID. Filter by severity, rule and status. Choose a case, edit its status or note, and save. Review the confirmation. |
| AI Knowledge Assistant | Ask for documented definitions and expand source citations |
| AI Operations Copilot | Ask for historical counts and explain the data and documentation sources. Include supported scope in the question. |

Each assistant handles questions independently. Dashboard filters belong to their own page. Clear chat affects the selected assistant's display history. Look at the response mode to distinguish Groq-selected evidence from non-LLM fallback. Try “How many orders were late at ST009?” and “How is inventory stock variance defined?”

Developer acceptance confirmed readback of existing resolution notes. Use an authorized isolated SQLite database for a new write test. For the inventory discrepancy procedure, expect an Unsupported procedure message and a provisional threshold strictly greater than 10 units. [Developer UAT](19_final_uat_report.md)

Empty tables can result from a restrictive set of filters. For absent curated data, check authorized file provisioning. For resolution writes, check SQLite access. If live responses fall back, confirm environment-variable presence and approved provider access without printing keys. See the [deployment guide](09_deployment_guide.md).
