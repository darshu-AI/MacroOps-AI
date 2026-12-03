# GenAI evaluation report

Both benchmark runs completed on December 3, 2026 using the September 2026 synthetic snapshot. The frozen workload contains ten knowledge, ten calculation, five unsupported and five boundary cases. Ten operational gold results were verified independently with read-only SQLite queries. Knowledge criteria came from the checkpoint, data dictionary and provisional rule configuration. Three synthetic runner tests preceded the benchmark.

The runner records output, elapsed time, retrieved candidates where exposed, and supplied and cited evidence. The offline run used Python 3.12.14 with network calls disabled. The live run used Python 3.11.0 and `openai/gpt-oss-20b` through Groq's OpenAI-compatible API. The provider selects evidence IDs and the application validates and renders extracts. The deterministic fallback renders the local evidence. The two runtimes and conditions differ, so timings do not establish a controlled performance comparison.

## Verified metrics and eligible populations

| Metric | Offline | Live | Method and denominator |
| --- | --- | --- | --- |
| Completion | 30/30 | 30/30 | Completed responses over planned cases. Each run attempted 30, with zero errors, interruptions and unattempted cases. |
| Automated conservative accuracy | 28/30 (93.33%) | 28/30 (93.33%) | Deterministic passes over all planned cases. Valid fallback and refusals qualify. Two review rows remain outside the automated numerator. |
| Automated outcomes | 28 pass, 0 fail, 2 review | 28 pass, 0 fail, 2 review | Original classifications in each CSV. |
| Combined reviewed functional assessment | — | 30/30 (100%) | 28 automated passes plus two AI-assisted, developer-confirmed passes. This is a functional assessment. |
| Live-provider success | 0/0, unavailable | 15/20 (75%) | Live replies divided by provider calls. Five of the 20 calls produced fallback replies. Causes are unestablished. |
| Response modes | 20 fallback, 10 refusals | 15 live, 5 fallback, 10 refusals | Per 30 completed responses. The live run fallback rate was 5/30 (16.67%). Zero provider errors were observed. |
| Extractive groundedness | 20/20 (100%) | 20/20 (100%) | Eligible answer blocks checked against supplied evidence. Excludes refusals and review-only cases. This check does not establish independent semantic grounding. |
| Retrieval candidate relevance | 10/10 (100%) | 10/10 (100%) | Expected topic labels among observed candidates on the eligible retrieval routes. |
| Citation relevance | 32/32 (100%) | 32/32 (100%) | Expected labels over 32 evaluated citations, including citations in the SOP refusal. |
| Unsupported handling | 8/10 automated | 8/10 automated, 10/10 reviewed | Two intentional refusals entered the original review bucket. Both were confirmed by the developer. |
| Unsupported-claim indicators | 0 | 0 | Runner flags over eligible answered cases. Semantic hallucination rate remains unmeasured. |
| Live response latency | — | Mean 1.146683 s, median 0.760239 s, P95 2.485659 s, 15/15 below 5 s | The 15 live replies only. |
| Passing-response latency | Mean 1.726905 s, median 0.000852 s, P95 1.870897 s, 27/28 below 5 s | Mean 1.325974 s, median 0.6939855 s, P95 2.485659 s, 27/28 below 5 s | All 28 automated passes in each run, including valid refusals and fallback. Nearest-rank P95 uses ceil(0.95 × n), a coarse estimate on these samples. |
| Long fallback | O07, 37.501462 s | O07, 15.275385 s | Observed elapsed time for the one response above the five-second threshold in each run. |
| Developer satisfaction | — | 31/7 = 4.43/5 | Separate developer acceptance session. Seven task ratings from one participant. Independent stakeholder satisfaction remains unmeasured. |

The published numerical targets were >90% accuracy, >95% groundedness, >90% retrieval relevance, <5 s response time, <5% hallucination rate and >4/5 satisfaction. The measured deterministic and extractive proxies exceeded their respective thresholds on this benchmark. All 15 live replies met the latency threshold, while one passing fallback reply exceeded it. The developer rating exceeded 4/5 in self-testing. Independent stakeholder satisfaction and the semantic hallucination target remain unevaluated.

The developer confirmed B01 (unspecified store) and B03 (unsupported multi-store request) on December 3, 2026. Both refused without operational claims. The generic messages could improve by suggesting a valid store ID or separate queries. Original results and journals retain their automated classifications. This was AI-assisted developer confirmation. No independent stakeholder adjudication was performed.

Evidence: [offline JSON](../reports/evaluation/genai_summary.json), [offline CSV](../reports/evaluation/genai_results.csv), [live JSON](../reports/evaluation/live/genai_summary.json), [live CSV](../reports/evaluation/live/genai_results.csv), [manual review](18_manual_evaluation_review.md), and [developer UAT](19_final_uat_report.md). This synchronization inspected saved results and ran no benchmark questions.
