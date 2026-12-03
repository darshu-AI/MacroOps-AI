# Release checklist

| Gate | Status | Evidence or action |
| --- | --- | --- |
| Local Git initialized | Completed | Empty repository initialized on main during this sprint. Git ownership was resolved using a command-scoped trust setting for the known workspace. |
| GitHub account check | Completed | Authenticated connector responded. No remote mutation. |
| Source release boundaries | Partial | Keep existing baseline uncommitted. Use reviewed explicit paths for new deliverables. Review runtime source before any external release. |
| Credentials and private materials | Completed for reviewed local files | Repository scan reports filenames only. Root private project PDF, datasets, SQLite files, private scratch directories, journal and secret files are excluded. |
| Artifact audit | Partial | Raw orders are 12.1 MiB, curated orders 35.8 MiB, working SQLite about 98.8 MiB. Do not stage these. Screenshots remain local unless reviewed. |
| Dependencies and startup | Completed | Existing pinned direct dependencies and local startup documented. |
| Cloud data and persistent SQLite | Blocked | Requires authorization and a private provisioning and writable-volume arrangement. |
| Live benchmark and developer acceptance | COMPLETED | [Live evaluation](06_genai_evaluation_report.md) and [developer UAT](19_final_uat_report.md) are recorded. |
| Independent stakeholder UAT and isolated write | PENDING USER ACTION | Recruit stakeholders and verify a new write on an authorized SQLite copy. |
| External publication | Pending user action | Authorize target repo and hosted environment before pushing or deploying. |

No software license was assigned. Source and data redistribution permission must be established before broader release. See the [deployment guide](09_deployment_guide.md).

Local staging failed with Permission denied while creating .git/index.lock. The index is empty and there are no commits. See [the owner PowerShell handoff](17_local_git_handoff.md).
