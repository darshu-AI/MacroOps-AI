# Business impact analysis

## Operational problem and stakeholders

Fulfillment managers need to see where delivery promises were missed, inventory supervisors need to inspect stock variance, and frontline teams need case status and the definition behind each KPI. Separate order, picking and delivery views can force manual reconciliation. A narrative answer without its cohort or source can lead to inconsistent follow-up.

## Observed prototype evidence

| Capability | Observed evidence | Potential value |
| --- | --- | --- |
| Visibility | 100,000 orders and a provisional 97,449-order delivered cohort. All five UI reconciliation groups passed in the prior sprint. | Shared denominators for operational reviews. |
| Triage | Case severity and resolution notes remain visible across refresh in the prior smoke check. | Better continuity across shifts when an authorized deployment preserves storage. |
| Decision support | Independent query and Copilot agree on 870 late orders for ST009. The system offers a cited check. | Less time searching separate reports. A root-cause investigation still needs additional data. |
| Knowledge | The SOP scenario returns the provisional threshold and identifies the missing approved procedure. | Reduces the risk of treating an example rule as policy. |

Developer self-testing recorded six full passes, one qualified pass and 4.43/5 across seven tasks from one participant. UAT verified existing-record persistence. Independent stakeholder satisfaction and a new isolated-write session remain pending. [Developer UAT](19_final_uat_report.md)

## How to measure potential impact

Pilot in an approved setting. Compare time to complete the same lookup in the existing workflow and the prototype, using paired tasks and an agreed stopping rule. Report median and range, completion quality, and rework. Potential weekly time reclaimed equals the observed median minutes saved per successful task multiplied by the number of such tasks. Any labour-cost estimate then requires an approved hourly rate and subtracts operating and adoption costs. No elapsed workflow savings, costs, ROI, or real operational gains were measured here.

Scale considerations include the cold cost of scanning the case register, provider limits, persistent storage, multi-user writes and coverage gaps. Only 25,000 orders have linked picking and delivery. Unresolved business definitions, authorized data handling and approved SOPs affect applicability. An evaluation on terminal synthetic orders cannot establish production impact.
