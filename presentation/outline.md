# Final presentation outline

## 1. MacroOps AI

Intelligent Fulfillment & Last-Mile Operations

- Final internship project
- Historical synthetic snapshot · September 2026

Speaker notes — Introduce yourself. The internship schedule was September through November 30, 2026. This local delivery was assembled December 3.

## 2. Operational context is scattered

Teams need a common view of service performance.

- Order status and warehouse records have different coverage.
- SLA metrics require a documented denominator.
- Shift handoff depends on visible case status and notes.

Speaker notes — Explain the cost of searching separate sources without asserting measured delays.

## 3. Three product objectives

Make each number and recommendation traceable.

- Reconcile operational KPIs across pandas and SQLite.
- Filter orders and capture case resolution.
- Answer supported questions with cited evidence.

Speaker notes — Introduce the five P0 workflows and clarify that the scope is historical.

## 4. The snapshot covers 100,000 orders

Synthetic dataset · September 2026

- 97,449 delivered orders
- 25,000 with picking and delivery records
- 2,551 cancelled or failed orders

Speaker notes — The delivered cohort is the provisional denominator. Linked operational coverage is limited.

## 5. One workspace for five P0 workflows

Dashboard, SLA monitoring, exceptions and two assistants

- Explore performance and filter an order cohort.
- Review exceptions and save resolution evidence.
- Ask for a definition or a read-only operational calculation.

Speaker notes — The six navigation destinations organize five capabilities.

## 6. How the system handles evidence

The local snapshot feeds both the product and the assistants.

- Raw manifest and validation
- Curated CSV and SQLite
- Streamlit views and read-only calculations
- Validated evidence selection or fallback

Speaker notes — Groq selects evidence IDs on supported requests. SQLite stores exception notes separately from original raw files. See research/figures/01_architecture.svg.

## 7. The dashboard exposes its denominator

Actual screenshot from the local workspace



Speaker notes — Point to 100,000 total and 97,449 delivered orders. Explain that all five reconciliation groups passed in the previous smoke test.

## 8. SLA filters lead to actionable records

September 2026 historical scope

- ST009 and Delivered_Late yield 870 orders.
- CSV export keeps the selected filters.
- Exception Resolution preserves case IDs, status and notes.

Speaker notes — Show a previously saved resolution, or use an isolated database for a write.

## 9. Knowledge answers cite documentation

SLA breach rate is defined over delivered orders.

- Lexical retrieval from verified project passages.
- Approved SOP material is currently unavailable.
- The response mode is visible alongside source IDs.

Speaker notes — Ask how the SLA breach rate is calculated. Explain the missing approved SOP in the inventory scenario.

## 10. Copilot combines data and a definition

How many orders were late at ST009?

- 870 Delivered_Late orders
- D1 identifies the operational calculation.
- S1 documents the cohort and the suggested check guides review.

Speaker notes — The independent SQL query agrees. The evidence cannot establish why the store was late.

## 11. Live and offline benchmarks completed 30/30

93.33% automated accuracy (28/30) · 100% reviewed function (30/30)

- 100% extractive grounding (20/20 eligible answers)
- 100% retrieval relevance (10/10 eligible candidates)
- 75% provider success (15/20) · 1.147 s mean (15 live replies)

Speaker notes — The historical product regression passed 71 tests. Live Groq returned 15 evidence selections, five fallback replies and ten refusals. Citation relevance was 32/32. One fallback took 15.275 s. Automated accuracy is separate from reviewed function and provider success. Semantic hallucination remains unmeasured.

## 12. Business value requires a pilot

Observed feasibility and a measurable next experiment

- Reviewers can see cohort rules with the numbers.
- Saved case notes support continuity across shifts.
- Measure paired task time and rework with authorized users.

Speaker notes — No realized time savings, costs or production improvements were measured.

## 13. Local release is documented

Hosted operation depends on access and storage.

- Restricted data needs approved provisioning.
- SQLite persistence across host restarts requires verification.
- GitHub and deployment need approval before publication.

Speaker notes — The local repository was initialized. Sandbox permissions prevented staging. No hosted URL exists.

## 14. Developer acceptance is recorded

4.43/5 across seven task ratings from one developer

- Six full passes, one qualified pass, zero failures.
- Existing case persistence survived refresh.
- Independent UAT and a new isolated write remain pending.

Speaker notes — UAT-05 was an Unsupported procedure outcome. It cited the provisional absolute variance threshold strictly greater than ten units and disclosed the missing approved SOP. It was not a live LLM response.

## 15. A verified local operations prototype

71 historical product tests passed

- Reviewed functional assessment reached 30/30.
- Git checkpoint, authorized hosting and Overleaf remain open.
- Stakeholder UAT and demo recording are still pending.

Speaker notes — Developer acceptance supports demonstration preparation. It does not establish independent stakeholder satisfaction or production readiness. Use authorized data provisioning and prove SQLite persistence on the target host.
