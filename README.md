# MacroOps AI

MacroOps AI is a local Streamlit application for **Intelligent Fulfillment & Last-Mile Operations**. It brings order performance, SLA definitions and exception review into one workspace. Its aim is to make operational numbers traceable and give users a clear boundary when the evidence cannot answer a question.

## P0 capabilities

| Capability | Workspace destination |
| --- | --- |
| Operations Dashboard | Overview and Operations Command Center |
| Order SLA Monitoring | Order & SLA Intelligence |
| Exception Management | Exception Resolution |
| RAG Assistant | AI Knowledge Assistant |
| AI Operations Copilot | AI Operations Copilot |

## Architecture and data

Streamlit and native charts present pandas calculations and SQLite reconciliation. The raw manifest and curation scripts produce a historical analytical snapshot. The knowledge assistant retrieves reviewed passages. Copilot invokes allowlisted read-only operations and pairs data with documentation. The optional Groq backend selects evidence IDs, and the app validates and renders supported extracts. A deterministic fallback uses the same evidence.

The **September 2026** synthetic snapshot contains 100,000 orders. The provisional delivered SLA denominator is 97,449. Only 25,000 orders have linked picking and delivery records. Cancelled and failed orders are tracked separately. For this snapshot, 10,057 historical near misses satisfy the provisional 60-minute completed-order window. Active-order prediction is outside the implemented scope. Data and institutional materials require permission before redistribution.

| Directory | Purpose |
| --- | --- |
| `app/`, `.streamlit/` | Interface and theme |
| `src/macroops/`, `configs/` | Data access, KPI rules, exception handling, and assistant integration |
| `scripts/`, `tests/` | Stage 1 data preparation and product regression |
| `evaluation/`, `reports/evaluation/` | Frozen benchmark, evaluator, aggregate evidence and case results |
| `docs/`, `research/`, `presentation/` | Verification, release documentation, paper, diagrams and final deck |

## Local setup

Use Python 3.11 from the project root. On Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/validate_raw_data.py
# Fresh authorized workspace only, if curated data and SQLite are absent:
python scripts/build_curated_data.py
python scripts/validate_curated_data.py
python -m streamlit run .\app\streamlit_app.py --server.address 127.0.0.1 --server.port 8501
```

On macOS or Linux, use `python3.11 -m venv .venv` and `. .venv/bin/activate`, then run the same Python commands with `app/streamlit_app.py`. The original files must be provisioned separately in `Datasets/Dummy Data _Phase 03/`. Existing workspaces can validate their prepared data directly. Use a separate authorized database copy for practice resolution writes.

## Optional Groq setup

Set `MACROOPS_LLM_BASE_URL=https://api.groq.com/openai/v1`, `MACROOPS_LLM_MODEL=openai/gpt-oss-20b`, and an authorized `MACROOPS_LLM_API_KEY` in the launching environment. Use a secret manager or session environment for the key. The project does not load `.env` automatically. In unconfigured environments the UI displays the non-LLM fallback when applicable. See the [.env template](.env.example) and [deployment guide](docs/09_deployment_guide.md).

## Testing and actual results

```powershell
python -B run_suite.py
python -B -m unittest evaluation.test_runner -v
python -B evaluation/run_genai_evaluation.py --mode offline
```

The previous product regression reported **71 passed** in 295.858 seconds. The final sprint used those saved results. It independently validated ten benchmark reference queries and ran three new synthetic evaluator tests. The offline and live benchmarks each completed **30/30** cases. The live run recorded **28/30 automated passes (93.33%)**, **15/20 live-provider successes (75%)**, and **30/30 combined reviewed functional passes** after the developer confirmed B01 and B03. Developer acceptance recorded six full passes, one qualified pass, and **4.43/5** across seven ratings from one participant. See the [evaluation report](docs/06_genai_evaluation_report.md), [manual review](docs/18_manual_evaluation_review.md), and [developer UAT](docs/19_final_uat_report.md).

## Release and next steps

Local deployment instructions are ready. Hosted release requires authorization, approved data provisioning and verification of persistence. Future work includes approved SOP coverage, review of provisional KPI definitions, and broader semantic evaluation. Production gains and independent stakeholder satisfaction are unmeasured. See the [deployment guide](docs/09_deployment_guide.md) and [submission checklist](docs/FINAL_SUBMISSION_CHECKLIST.md).
