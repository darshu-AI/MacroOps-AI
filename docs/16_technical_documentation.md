# Technical documentation

## Runtime and data lineage

The Streamlit entry point resolves the checkout and uses `configs/paths.yaml`. Raw preflight compares files with `docs/data/raw_manifest.sha256`. The build derives curated CSV, SQLite and lineage reports. The analytics loader prefers SQLite and supports curated CSV fallback. Dashboard reconciliation and exception saves use SQLite. Read-only evaluation SQL independently checks expected values.

## Module boundaries

- `src/macroops/kpi/` supplies verified aggregations, cohort labels and reconciliation.
- `src/macroops/sla/monitor.py` applies order filters and computes delivered-cohort summaries.
- `src/macroops/exceptions/` detects enabled rules, preserves stable IDs and records resolution state and notes. Local writes require a writable database.
- `src/macroops/knowledge.py` ranks a small curated passage catalog. Review and extend source material only with appropriate approval.
- `src/macroops/assistant.py` checks boundaries, routes supported questions, supplies evidence IDs and validates the selected extracts before returning mode, text and sources.
- `src/macroops/llm.py` reads environment values for Groq-compatible chat completion. The provider returns source choices. The application renders validated source text. Transport or validation problems can result in a labelled local fallback.

A session stores chat display history. Assistant requests remain single-turn. Unsupported scope, causal attribution and resolution write requests are handled explicitly. A provisional threshold is not approved policy. The historical dataset cannot support active-order risk prediction.

## Verification evidence

The saved offline run used Python 3.12.14 and the saved Groq live run used Python 3.11.0. Recorded response modes distinguish provider-selected extracts, local fallback and intentional refusal. Links to both original result sets, developer-confirmed functional review and UAT are in the [evaluation report](06_genai_evaluation_report.md).

## Operations

Refer to the [deployment guide](09_deployment_guide.md) for setup, environment configuration, recovery, and persistence. In reproduction and review, preserve the [raw manifest](data/raw_manifest.sha256), [curated lineage](data/stage1_lineage.md) and [benchmark journal](06_genai_evaluation_report.md).
