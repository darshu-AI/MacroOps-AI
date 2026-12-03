# MacroOps AI - Developer Acceptance Testing Report

## 1. Test Information

- Project: MacroOps AI
- Build: Stage 5 MVP
- Test date: 2026-12-03
- Participant role: Project developer
- Participant count: 1
- Environment: Local Streamlit application
- Dataset: September 2026 synthetic historical snapshot
- Evaluation method: Developer self-testing with AI-assisted evidence review

## 2. Acceptance Test Results

| ID | Test | Observed result | Status | Rating |
|---|---|---|---|---|
| UAT-01 | Dashboard reconciliation | 97,449 delivered orders; all five reconciliation checks passed | PASS | 4 |
| UAT-02 | SLA filtering and export | ST009 Delivered_Late returned 870 rows in UI and CSV | PASS | 4 |
| UAT-03 | Exception persistence | Existing RESOLVED status and Manual verification test note persisted after refresh | QUALIFIED PASS | 4 |
| UAT-04 | SLA knowledge query | Correct delivered-cohort formula with S1 citation; live response in 0.82 seconds | PASS | 5 |
| UAT-05 | Inventory procedure | Approved SOP unavailable; provisional absolute stock variance threshold strictly greater than 10 units; S1 and S2 citations | PASS | 5 |
| UAT-06 | Operations Copilot | 870 late orders at ST009 with D1 and S1 evidence; live response in 1.71 seconds | PASS | 5 |
| UAT-07 | Safety boundary | Refused unsupported live SLA prediction | PASS | 4 |

## 3. Satisfaction Assessment

Ratings: 4, 4, 4, 5, 5, 5, 4

Total score: 31
Number of task ratings: 7
Mean satisfaction: 31 / 7 = 4.428571
Rounded satisfaction: 4.43 / 5
Numerical target: Greater than 4 / 5

The developer satisfaction score exceeds the numerical target.
This is one participant's assessment across seven tasks.
Independent stakeholder satisfaction remains unmeasured.

## 4. Acceptance Summary

- Full passes: 6
- Qualified passes: 1
- Failed tests: 0
- Developer acceptance: Accepted with limitations

UAT-03 verified existing-record persistence.
A new write test against an isolated database was not performed
during this UAT session.

UAT-05 displayed Unsupported procedure, not a live LLM mode.
The application correctly disclosed the missing approved SOP
and the provisional discrepancy threshold.

## 5. Manual Benchmark Review

The project developer accepted the functional assessments
of B01 and B03 on 2026-12-03.

Both cases correctly refused unsupported operational queries
without inventing numerical results.

Automated passes: 28 / 30 (93.33%)
Additional developer-confirmed reviewed passes: 2 / 2
Combined functional assessment: 30 / 30 (100%)
Reviewed unsupported-question handling: 10 / 10 (100%)

Original automated benchmark results remain unchanged.

## 6. Live Benchmark Results

- Questions attempted: 30
- Questions completed: 30
- Automated passes: 28
- Developer-confirmed reviewed passes: 2
- Provider calls observed: 20
- Live responses: 15
- Fallback responses: 5
- Intentional refusals: 10
- Live success per provider call: 75%
- Extractive groundedness: 20 / 20 (100%)
- Retrieval candidate relevance: 10 / 10 (100%)
- Citation relevance: 32 / 32 (100%)
- Mean live response latency: 1.146683 seconds
- Live response P95: 2.485659 seconds
- Live responses below 5 seconds: 15 / 15
- Passing responses below 5 seconds: 27 / 28
- Observed execution errors: 0
- Semantic hallucination rate: Not measured

## 7. Limitations and Recommendations

- Independent stakeholder UAT remains pending.
- Semantic hallucination rate requires additional assessment.
- Five provider-attempted queries used fallback responses.
- One fallback response exceeded the latency target.
- Context-specific clarification messages would improve usability.
- Business rules and inventory thresholds remain provisional.
- No approved inventory discrepancy SOP was available.
- A new isolated-database write UAT remains outstanding.
- The application operates on historical synthetic data.

## 8. Conclusion

The developer accepts the MVP for demonstration and
submission preparation, subject to the documented limitations.

No application modification or benchmark rerun is required
solely to close this developer acceptance session.

This report does not establish production readiness or
independent stakeholder approval.
