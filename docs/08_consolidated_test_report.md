# Consolidated test report

| Evidence | Outcome | Basis |
| --- | --- | --- |
| Product baseline | 71 tests passed in 295.858 seconds, with zero failures, errors or skips | Historical UI sprint. No rerun in the synchronization. |
| Offline benchmark | 30/30 completed, 28 automated passes and two review cases, zero execution errors or provider calls | Python 3.12.14 |
| Live benchmark | 30/30 completed, 28 automated passes, two review cases, zero execution errors. 15/20 provider calls yielded live responses. | Python 3.11.0, Groq `openai/gpt-oss-20b` |
| Developer-confirmed functional review | 30/30 combined, including B01 and B03. Unsupported handling 10/10 reviewed. | AI-assisted review accepted by developer, December 3, 2026 |
| Developer UAT | 6 full passes, 1 qualified, 0 failed. 31/7 = 4.43/5, one participant. | Existing-record persistence covered. New isolated write and independent stakeholder UAT pending. |

The [evaluation report](06_genai_evaluation_report.md) supplies measured denominators and links to the original CSV and JSON artifacts. See the [manual review](18_manual_evaluation_review.md) and [developer acceptance report](19_final_uat_report.md).
