# MacroOps AI — Session 0 Workspace Audit

**Project:** MacroOps AI – GenAI-Powered Fulfillment & Last-Mile Operations Intelligence Platform  
**Organisation:** MacroEdtech  
**Phase:** Phase 03 – GenAI Research  
**Audit date:** 2026-12-01  
**Workspace root:** current project root (`./`)  
**Audit scope:** Session 0 only — read-only inspection, verification, provider evaluation, and architecture proposal.

No application modules were implemented. No datasets were moved, renamed, overwritten, reformatted, or deleted. No credentials, environment variables, dependencies, Git configuration, or system settings were changed.

## Requirement labels

- **[PDF]** Explicitly stated in the official Phase 03 PDF.
- **[README]** Explicitly stated in the dataset README.
- **[REC]** Technical recommendation.
- **[CONFIRM]** Requires user confirmation.
- **[INFERRED]** Conclusion derived from inspected workspace contents.

The official Phase 03 PDF was initially not found by the first recursive scan. The user then supplied its exact path, and it has now been verified and inspected. Official requirements can therefore be checked against it and marked **[PDF]** where explicitly stated. This report records that correction; a page-by-page requirement traceability matrix is not part of Session 0.

## 1. Workspace structure

### 1.1 Complete observed tree

```text
./
├── Phase 03_GenAI Research_MacroEdtech.pdf  (2,471,333 bytes)
├── docs/
│   └── 00_workspace_audit.md
└── Datasets/
    └── Dummy Data _Phase 03/
        ├── delivery.csv    (2,979,929 bytes)
        ├── inventory.csv   (1,253,132 bytes)
        ├── picking.csv     (1,994,296 bytes)
        ├── orders.csv      (12,736,693 bytes)
        ├── workforce.csv   (393,929 bytes)
        └── README.txt      (712 bytes)
```

### 1.2 Existing items

| Category | Finding |
| --- | --- |
| Dataset folder | Present at `Datasets/Dummy Data _Phase 03/`. |
| Dataset files | All six expected files are present. |
| Hidden files | None found by recursive hidden-file inspection. |
| Source code | None found. |
| Documentation | No pre-existing `docs/` content; this audit report is the first document created. |
| Notebooks | None found. |
| Configuration files | None found. |
| Test files | None found. |
| Git metadata | No `.git` directory found. |
| Official PDF | Present in the project root at `Phase 03_GenAI Research_MacroEdtech.pdf`; exact path verified. |
| Approved SOP documents | Not found. |

### 1.3 Missing expected project scaffold

The following recommended areas do not yet exist: `configs/`, `docs/source/`, `docs/data/`, `docs/product/`, `docs/architecture/`, `docs/testing/`, `docs/experiments/`, `Datasets/processed/`, `src/`, `app/`, `tests/`, `notebooks/`, `reports/`, and `paper/`.

**[INFERRED]** The workspace is a clean starting point apart from the supplied datasets, the official PDF, and this audit report. No existing implementation needs to be preserved.

## 2. Dataset-location verification

The exact requested path `Datasets/Dummy Data _Phase 03/` was inspected directly.

| Expected file | Status | Size |
| --- | --- | ---: |
| `orders.csv` | Present | 12,736,693 bytes |
| `inventory.csv` | Present | 1,253,132 bytes |
| `picking.csv` | Present | 1,994,296 bytes |
| `delivery.csv` | Present | 2,979,929 bytes |
| `workforce.csv` | Present | 393,929 bytes |
| `README.txt` | Present | 712 bytes |

- **Missing expected files:** none.
- **Unexpected files in the dataset folder:** none.
- **README readability:** readable; 26 lines were read successfully.
- **Dataset folder was not modified:** confirmed by read-only inspection only.

### 2.1 README findings

The following are explicitly stated in `Datasets/Dummy Data _Phase 03/README.txt`:

- **[README]** The dataset is titled “MacroOps AI — Synthetic Operational Dataset”.
- **[README]** It was “Generated for prototype / analytics / AI evaluation use.”
- **[README]** Total rows: 200,000.
- **[README]** Orders: 100,000; Inventory: 40,000; Picking: 25,000; Delivery: 25,000; Workforce: 10,000.
- **[README]** Stated primary relationships:
  - `orders.order_id -> picking.order_id`
  - `orders.order_id -> delivery.order_id`
  - `orders.store_id -> inventory.store_id / workforce.store_id`
  - `inventory.sku_id` identifies products
  - `picker_id` and `rider_id` identify operational resources
- **[README]** Intended uses include business analytics and KPI dashboards, SLA risk prediction, exception management, AI Operations Copilot, RAG/GenAI demonstrations, and UAT/GenAI evaluation.
- **[README]** “All data is synthetic and should not be treated as real company data.”

**Important integrity note:** all dashboards, reports, experiments, papers, and demonstrations must label these data as synthetic/dummy prototype data. Results must never be presented as actual MacroEdtech operational results.

README claims about row counts, columns, keys, relationships, units, and data quality have **not yet been validated against the CSV contents**. That is Session 1 work.

## 3. Documentation availability and PDF verification

### 3.1 Availability

- Official Phase 03 PDF: **present and verified in the workspace**.
- Dataset README: **available and readable**.
- Approved SOPs for RAG: **not available in the workspace**.

The user supplied this exact path, which was verified without moving or copying the file:

```text
C:\Users\priya\Downloads\MacroOps-AI\Phase 03_GenAI Research_MacroEdtech.pdf
```

Relative project path: `Phase 03_GenAI Research_MacroEdtech.pdf`.

| Property | Verified value |
| --- | --- |
| File existence | Present at the exact supplied path. |
| Size | 2,471,333 bytes |
| PDF header | `%PDF-1.4` |
| Page count | 16 pages |
| SHA-256 | `53B5C0236880AD8760ECDC7C95C53EBB8199DA08C8D530C66BBCF143D3CAB451` |
| Text status | Text is present and extractable; the PDF is not image-only. |
| Modification | File was not moved, renamed, edited, or copied. |

The built-in PDF viewer was unavailable to the model, so inspection used already-installed local Python standard-library PDF stream and font-CMap parsing. No dependency was installed and no extracted text file was created. Text extraction introduced minor spacing artifacts and displayed a few glyphs as `?`, but section headings and substantive requirements were legible.

**Official requirements can now be checked against this PDF and labelled [PDF]** where explicitly stated.

### 3.2 Verified PDF contents

The following were observed by inspecting the extracted text from the 16 pages:

- **[PDF]** Page 1: cover note to team members; describes a three-month project from understanding the business problem through developing, testing, evaluating, and deploying the MacroOps AI solution. It shows the period **September 07, 2026 – November 30, 2026**.
- **[PDF]** Page 2: project description. MacroOps AI is a GenAI-powered fulfillment and last-mile operations intelligence platform for quick-commerce, e-commerce, and retail operations. It combines Generative AI, Machine Learning, Business Analytics, operational data, and workflow automation to identify issues, understand root causes, predict failures, and recommend actions.
- **[PDF]** Page 2: operational areas include order processing, inventory management, picking and packing, workforce productivity, rider allocation, delivery performance, SLA monitoring, and exception management. Intended users include Operations Managers, Fulfillment Managers, Delivery Operations Managers, Regional Managers, and frontline teams.
- **[PDF]** Page 3: business problem and industry context cover delayed picking, inventory discrepancies, stockouts, workforce constraints, rider availability, delivery delays, and SLA risks. The page presents five key operational questions; the extracted text clearly captured questions 3–5: what is likely to happen next, what the operations team should do, and how AI can assist frontline and management teams.
- **[PDF]** Page 4: project objectives include monitoring operations, detecting exceptions, analysing root causes, predicting risks, recommending actions, enabling natural-language interaction, supporting teams, and measuring business impact.
- **[PDF]** Pages 5–7: three-month roadmap:
  - Month 01 / September 2026: business discovery, product strategy, requirements, and project planning.
  - Month 02 / October 2026: data and analytics, AI/GenAI, product design, and MVP development.
  - Month 03 / November 2026: integration, testing, UAT, GenAI evaluation, deployment, and business impact.
- **[PDF]** Page 8: Phase 01 covers business discovery, stakeholder and user analysis, product strategy, and requirements definition. Deliverables include business problem statement, industry research, stakeholder map, AS-IS process map, pain-point analysis, product vision, personas, journeys, PRD, MVP scope, and product backlog.
- **[PDF]** Page 9: Phase 02 covers data foundation, business analytics, AI/ML including SLA Risk Prediction, RAG connected to approved SOPs and project knowledge, and an AI Operations Copilot combining SQL, analytics, business rules, ML, and GenAI. Key measures listed include order volume, delivery performance, picking productivity, inventory accuracy, stockouts, delivery distance, exception frequency, and SLA performance. SLA prediction factors listed include order age, item count, picking duration, store workload, inventory availability, rider availability, distance, and time of day.
- **[PDF]** Pages 10–11: Phase 03 covers MVP development, UX for managers and frontline users, Agile/Scrum execution, and system integration. The stated priorities are:
  - **P0 Core MVP:** Operations Dashboard, Order SLA Monitoring, Exception Management, RAG Assistant, AI Operations Copilot.
  - **P1 Enhanced Intelligence:** SLA Prediction, Frontline AI Assistant, Multilingual Interaction.
  - **P2 Future Capabilities:** Voice Interaction, Computer Vision, Advanced Multi-Agent Architecture.
- **[PDF]** Page 12: testing and GenAI evaluation cover functional, API, integration, error-handling, workflow, data, KPI, dashboard, relationship, and analytical-result validation. Stated GenAI targets are Answer Accuracy >90%, Groundedness >95%, Hallucination Rate <5%, Retrieval Relevance >90%, Response Time <5 seconds, and User Satisfaction >4/5. These are targets, not achieved results.
- **[PDF]** Page 13: UAT process and the example inventory-discrepancy scenario. The expected behaviour is to retrieve the relevant SOP, provide an accurate response, identify the escalation process, and present the supporting source where applicable.
- **[PDF]** Page 14: deployment follows Code → GitHub → Build → Deploy → Test → Monitor → Go Live and mentions Streamlit Community Cloud, Hugging Face Spaces, or Render for educational/prototype implementation.
- **[PDF]** Page 15: business-impact metrics include Exception Resolution Time, SLA Breach Rate, Inventory Accuracy, Picker Productivity, Manager Investigation Time, Employee Training Time, AI Adoption, and Operational Decision-Making Speed. It describes a before/after shift from manual analysis and reactive action toward AI monitoring, early risk detection, explanation, recommendation, human approval, and recorded resolution.
- **[PDF]** Page 16: mandatory submission requirements include following the project roadmap, continuously updating a research paper on Overleaf, creating and maintaining GitHub repositories, integrating project management, sharing progress every 15 days, and delivering an integrated final submission covering research, business understanding, project management, data and analytics, AI/GenAI, software development, product thinking, testing, deployment, and business impact.

A full requirement-by-requirement traceability matrix has **not** been produced in Session 0. Where a requirement is needed for a later decision, it must be checked against this PDF and labelled **[PDF]** explicitly.

**[CONFIRM]** Please provide approved SOP documents before RAG corpus construction. If no approved SOPs exist, synthetic demonstration SOPs may be proposed later, clearly labelled as synthetic, and only created after explicit approval.

## 4. Git status

The following commands were executed:

```text
git status --short --branch
git rev-parse --is-inside-work-tree
```

Both returned:

```text
fatal: not a git repository (or any of the parent directories): .git
```

**Finding:** the project root is not currently a Git repository.

**[REC]** Before the first commit, create a suitable `.gitignore` that excludes `.env` files, credentials, caches, large model artifacts, restricted datasets, local vector stores, and generated secrets. Add `.env.example` with placeholder variable names only. Initialise Git only after this is ready.

## 5. Provider evaluation

No credential values were requested, accessed, displayed, logged, or stored during this audit.

### 5.1 Official OpenCode documentation reviewed

| Document | URL | Access date |
| --- | --- | --- |
| OpenCode documentation index | <https://opencode.ai/docs/> | 2026-12-01 |
| OpenCode Providers | <https://opencode.ai/docs/providers/> | 2026-12-01 |
| OpenCode CLI Providers — connection and credential/account management | <https://opencode.ai/docs/cli/providers/> | 2026-12-01 |
| OpenCode Models | <https://opencode.ai/docs/models/> | 2026-12-01 |

The official documentation states:

- Connect a provider in the TUI with `/connect`, then select a model with `/models`.
- The equivalent CLI flow is `opencode auth login`.
- API-key entry and provider forms require an interactive terminal.
- `/connect` supports adding, activating, renaming, and deleting provider accounts.
- CLI account operations include `opencode auth list`, `opencode auth switch`, and `opencode auth logout`.
- Saved API keys and OAuth tokens are held in the local server database; the documentation advises managing them through `/connect` or `auth` commands rather than editing the database.
- OpenCode has native provider runtime packages for both `xai` and `openrouter`.
- OpenRouter is documented as a gateway using its native runtime and catalog; models use full OpenRouter IDs after the provider prefix.
- xAI is documented as supporting WebSocket reuse for supported routes.

### 5.2 Provider pricing documentation reviewed

| Document | URL | Access date |
| --- | --- | --- |
| xAI Pricing | <https://docs.x.ai/docs/pricing> | 2026-12-01 |
| OpenRouter Pricing | <https://openrouter.ai/docs/guides/overview/pricing> | 2026-12-01 |

Pricing is volatile; the figures below are observations from the cited pages on the access date, not permanent guarantees.

### 5.3 Practical comparison

| Dimension | xAI Grok direct API | OpenRouter API |
| --- | --- | --- |
| Model availability | Only xAI/Grok models. Current xAI pricing page lists Grok 4.7, 4.6, 4.5, 4.3, and 4.20 variants, subject to account and region. | Gateway catalog with 600+ models and 80+ providers on paid plans, subject to provider availability. |
| Coding-agent compatibility | Native OpenCode `xai` runtime. Direct model identity and xAI-specific behaviors are simplest. WebSocket support is documented. | Native OpenCode `openrouter` runtime. Full model IDs are required, for example `openrouter/<provider>/<model>`. Pin exact model IDs to avoid behavior drift. |
| Cost | Direct vendor list price. For example, the xAI pricing page observed `grok-4.7` at $2.00/input and $6.00/output per 1M tokens below 200k prompt tokens, with higher long-context rates. Cached-input and batch discounts are documented. | Inference is billed at each provider’s list price. Standard plan adds a 5.5% platform fee when buying credits; Business adds 8%. BYOK and enterprise fee arrangements differ. Free tier has daily request limits. |
| Reliability | Fewer routing layers; potentially more consistent latency and behavior. No multi-provider fallback if the vendor/model is unavailable. | Automatic routing/fallback can improve availability; the documentation states failed attempts are not charged for model tokens. Routing can affect latency; pinning a provider improves consistency. Adds a gateway dependency. |
| Setup | Interactive API-key entry through `/connect` or `opencode auth login`; no browser authentication should be assumed. | Same OpenCode interactive flows; `OPENROUTER_API_KEY` or an account connection is used. Do not assume browser-based API-key entry. |
| Governance | Direct vendor billing and account controls. | Workspaces, per-key credit caps, activity logs, budget controls, and provider-routing policies are documented on paid plans. |

### 5.4 Recommendation

**[REC]** Choose **OpenRouter** as the development agent provider for this research project, with a single pinned coding model and a hard budget limit.

Reasoning:

1. The project will compare multiple LLM, embedding, and RAG approaches; a gateway reduces provider-switching friction.
2. Routing/fallback and workspace spend controls are useful during research and testing.
3. A provider-agnostic deployed application can still be built independently of the development agent provider.
4. Direct Grok is simpler and may cost less for a user who intends to use only Grok models, but it limits model choice and fallback.

**Confirmed by user:** **OpenRouter** was selected for OpenCode CLI. No provider authentication was configured during Session 0.

When authentication is required, you must enter your own key through OpenCode’s supported interactive flow (`/connect` or `opencode auth login`). I will not ask you to paste a key into this conversation, and I will not display, echo, log, or hardcode it. The deployed application’s runtime API key must remain separate from the development agent’s key.

## 6. Proposed architecture

All items in this section are **[REC]** and require approval before implementation.

### 6.1 Proposed folder structure

```text
./
├── configs/
│   ├── paths.yaml
│   └── app.yaml.example
├── Datasets/
│   ├── Dummy Data _Phase 03/       # original files remain unchanged
│   ├── processed/                  # derived data only
│   └── external/                   # only if explicitly approved
├── docs/
│   ├── source/                     # PDF and verified source metadata
│   ├── data/
│   ├── product/
│   ├── architecture/
│   ├── testing/
│   ├── experiments/
│   ├── progress/
│   └── 00_workspace_audit.md
├── reports/
│   └── data_profile/
├── src/macroops/
│   ├── data/
│   ├── kpi/
│   ├── exceptions/
│   ├── ml/
│   ├── rag/
│   ├── copilot/
│   └── api/
├── app/
├── tests/
├── notebooks/
├── paper/
├── scripts/
├── .env.example
├── .gitignore
├── pyproject.toml
├── README.md
├── TASKS.md
└── PROJECT_STATUS.md
```

`configs/paths.yaml` will define the default raw dataset path as `Datasets/Dummy Data _Phase 03/`, with an optional `MACROOPS_DATA_DIR` environment-variable override. This keeps paths relative and configurable and avoids machine-specific absolute paths in source code.

### 6.2 Technology stack

| Layer | Recommendation | Justification |
| --- | --- | --- |
| Language | Python 3.11+ | Suitable for data analysis, ML, APIs, evaluation, and research reproducibility. |
| Data processing | pandas | Adequate for 200k synthetic rows and straightforward KPI validation. |
| Analytical store | DuckDB, with SQLite as a simpler fallback | Fast local SELECT-based analytics; supports independent SQL/pandas KPI reconciliation. |
| Backend | FastAPI | Lightweight typed APIs with clear validation and testing support. |
| UI | Streamlit | Fastest path to separate manager and frontline prototype workflows. |
| Baseline ML | scikit-learn | Transparent baselines and standard evaluation tools. |
| Advanced ML | LightGBM only after baseline comparison | Add complexity only if the validated target and features justify it. |
| Vector search | Chroma for local persistence; FAISS if lower-level control is needed | Suitable for a small approved SOP corpus with source references. |
| Embeddings | Local sentence-transformer model first; approved API only if necessary | Avoids unnecessary paid calls and data upload. Any dependency or network use requires approval. |
| LLM client | Provider-agnostic interface with runtime configuration | Prevents coupling the application to the development agent provider. |
| Testing | pytest | Unit, integration, KPI, data-validation, and API tests. |
| Code quality | ruff | Fast linting and formatting with minimal configuration. |

No unnecessary frontend framework, orchestration platform, container stack, or cloud service is proposed for the MVP.

### 6.3 Application architecture

```text
Raw synthetic CSVs
  -> checksum and preflight validation
  -> reproducible cleaning/transformation scripts
  -> Datasets/processed/ + transformation log
  -> DuckDB/SQLite analytical store
  -> KPI, exception, rules, and ML services
  -> RAG index over approved sources only
  -> guarded copilot tool layer
  -> FastAPI
  -> Streamlit manager/frontline interfaces
  -> evaluation, audit logs, and reports
```

Key design rules:

- Raw CSVs are read-only inputs. Derived tables are written only under `Datasets/processed/`.
- Every pipeline run verifies expected files, columns, and SHA-256 checksums before processing.
- The copilot’s SQL tool is read-only, SELECT-only, table-allowlisted, row-limited, and logged.
- The LLM may explain or recommend only from actual tool outputs and retrieved sources. If evidence is unavailable, it must answer: **“Cannot answer from the available sources.”**
- RAG answers display supporting references and support an explicit no-answer path.
- All results derived from the supplied files are labelled as synthetic/dummy prototype results.

### 6.4 Development sequence after approval

1. **WS2 — Data foundation:** checksums, README verification, profiling, data dictionary, relationships, quality issues, SLA target and leakage analysis.
2. **P0 core:** Operations Dashboard, Order SLA Monitoring, Exception Management, RAG Assistant, AI Operations Copilot.
3. **Continuous WS11 testing:** data, KPI, API, integration, error-handling, workflow, and dashboard-accuracy tests.
4. **WS7 — SLA Risk Prediction [P1]:** only after target derivation and leakage controls are approved.
5. **WS12 — GenAI evaluation and UAT:** measured results only; targets are not reported as achievements.
6. **WS13/WS14 — Deployment and business impact:** only after publishing/permission decisions and real or clearly labelled simulated measurements.
7. **Parallel workstreams:** WS1, WS9, WS10, and WS15–WS17 as appropriate, without displacing P0 priorities.

### 6.5 Testing strategy

- Unit tests for parsing, KPI formulas, rules, and guardrails.
- Independent KPI calculation with both SQL and pandas, followed by comparison.
- Data preflight tests for expected paths, schemas, checksums, and row counts.
- Relationship tests for keys, coverage, orphan records, and timestamp ordering.
- API tests for validation, error handling, and read-only tool enforcement.
- Dashboard tests that compare displayed values with canonical KPI outputs.
- Retrieval tests for citation correctness, source grounding, and no-answer behavior.
- ML tests for deterministic seeds, leakage-safe feature sets, fixed splits, and reproducible metrics.
- No test is reported as passed unless it has actually been executed and observed.

## 7. Initial risks and blockers

| ID | Risk / blocker | Severity | Status |
| --- | --- | --- | --- |
| R-01 | Official Phase 03 PDF was initially reported missing. | High | **Resolved** — exact path verified; PDF inspected; official requirements can now be checked against it. |
| R-01a | Requirement-by-requirement traceability to the PDF has not yet been produced. | Medium | Open — do not claim full [PDF] coverage until a traceability matrix is prepared. |
| R-02 | Data is explicitly synthetic; business impact and operational claims must not be presented as real. | High | Controlled by labelling rule; must be enforced in every deliverable. |
| R-03 | No Git history exists. | Medium | Open — create `.gitignore` before initializing Git. |
| R-04 | Provider and credential method were undecided. | Medium | **Resolved** — OpenRouter selected by user; no credentials configured in Session 0. |
| R-05 | Approved SOP documents are absent; grounded RAG cannot be built yet. | High | Deferred — user chose to defer RAG. |
| R-06 | Stated deadline was November 30, 2026; current date is December 1, 2026. | Medium | Open — user chose no schedule yet; do not create a revised schedule. |
| R-07 | SLA label, target definition, feature availability, and leakage risk are unknown pending CSV inspection. | High | Deferred to Session 1. |
| R-08 | README relationship and row-count claims are not yet validated against actual data. | Medium | Deferred to Session 1. |
| R-09 | Python/toolchain versions and installed packages were not inspected in Session 0. | Low | Deferred until implementation is approved. |
| R-10 | Permission to publish dummy datasets or deploy externally is unknown. | Medium | Deferred to WS13; explicit approval required. |
| R-11 | PDF text extraction had minor spacing artifacts and a few unreadable glyphs. | Low | Controlled — section headings and substantive requirements were legible; visual traceability should be used for exact wording. |

## 8. Confirmation status

| Item | Status |
| --- | --- |
| Official Phase 03 PDF | **Resolved** — exact path verified and PDF inspected. Official requirements can now be checked against it. |
| OpenCode CLI provider | **Selected** — OpenRouter. No key was requested, displayed, or configured in Session 0. |
| Submission deadline | **No schedule yet** — do not create a revised schedule without further instruction. |
| RAG knowledge base | **Deferred** — no SOP documents requested or created. |
| Progression to Session 1 | **Not approved** — stop after this PDF verification and audit update. |

## 9. Session 0 closeout

**Completed:** read-only workspace audit, dataset-path verification, README inspection, Git status check, provider comparison, architecture proposal, exact-path PDF verification, PDF content inspection, and this corrected report.

**Correction applied:** the official Phase 03 PDF was found at the exact user-supplied project-root path after the first recursive scan missed it. It was not moved, copied, renamed, or modified. The audit now records that official requirements can be checked against it.

**Not completed by design:** requirement-by-requirement traceability matrix, dataset profiling, raw-data checksum manifest, cleaning, transformation, model training, application code, API setup, dependency installation, Git initialization, deployment, or any credential change.

**Next action:** wait for explicit approval before starting Session 1. Do not begin dataset work or implementation until that approval is given.
