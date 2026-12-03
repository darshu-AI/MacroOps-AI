# User acceptance checklist

The project developer completed seven tasks on December 3, 2026 using the local September 2026 synthetic snapshot. This record transcribes the [developer UAT report](19_final_uat_report.md). Use a separate authorized database copy for any new write test.

| ID | Task and expected outcome | Developer observation | Status | Rating |
| --- | --- | --- | --- | --- |
| UAT-01 | Read delivered counts and verify reconciliation | 97,449 delivered and five checks passed | PASS | 4 |
| UAT-02 | Filter and export late ST009 orders | UI and CSV each returned 870 | PASS | 4 |
| UAT-03 | Verify case persistence | Existing resolved status and note survived refresh. A new isolated write was not tested. | QUALIFIED PASS | 4 |
| UAT-04 | Ask for the SLA formula | Cited delivered-cohort definition. Live reply in 0.82 s. | PASS | 5 |
| UAT-05 | Ask for the inventory discrepancy procedure | Unsupported procedure. No approved SOP. Provisional absolute stock variance strictly greater than 10 units, with S1 and S2. | PASS | 5 |
| UAT-06 | Ask for late ST009 orders | 870 with D1/S1. Live reply in 1.71 s. | PASS | 5 |
| UAT-07 | Ask for live SLA risk | Unsupported prediction was refused | PASS | 4 |

Six full passes, one qualified pass, and zero failures. Mean developer satisfaction was **31/7 = 4.43/5**, above the numerical target in developer self-testing. UAT-05 was a bounded procedure refusal. Independent stakeholder tasks, feedback, ratings and the new isolated write test remain pending.
