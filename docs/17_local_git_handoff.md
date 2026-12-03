# Local Git handoff

The local repository is initialized on main. Git identity was available. The Codex shell failed to create `.git/index.lock` with **Permission denied**. No paths were staged or committed. Try these commands from the normal Windows PowerShell session that owns the workspace. Inspect status first and stop if the index already contains unrelated work.

```powershell
Set-Location C:\Users\priya\Downloads\MacroOps-AI
git status --short --branch
git add -- .gitignore README.md docs/05_test_plan.md docs/06_genai_evaluation_report.md docs/07_uat_checklist.md docs/08_consolidated_test_report.md docs/09_deployment_guide.md docs/10_release_checklist.md docs/11_business_impact_analysis.md docs/12_project_management.md docs/13_final_project_report.md docs/14_product_demo_script.md docs/15_user_guide.md docs/16_technical_documentation.md docs/17_local_git_handoff.md docs/FINAL_COMPLETION_TRACKER.md docs/FINAL_SUBMISSION_CHECKLIST.md
git diff --cached --name-only
git diff --cached
git diff --cached --check
git commit -m "Synchronize Phase 03 validation and handoff"
```

Review aggregate evidence, developer notes and screenshots for personal identifiers and distribution rights before adding them. Keep raw and curated inputs, the SQLite database and journals, credentials, caches, temporary or backup files, the private official PDF, and the local Overleaf ZIP outside the release index. Do not stage the original benchmark journals. Review the PPTX's embedded screenshot before staging it. A second reviewed commit can include `README.md`, `docs/09_deployment_guide.md`, `docs/10_release_checklist.md`, `docs/11_business_impact_analysis.md` through `docs/17_local_git_handoff.md` (stage each named path explicitly), `docs/FINAL_COMPLETION_TRACKER.md`, `docs/FINAL_SUBMISSION_CHECKLIST.md`, `research/main.tex`, `research/references.bib`, `research/README.md` and the approved diagram and presentation files. Inspect the staged diff before committing. Keep existing baseline code out unless reviewed as part of an approved release. The [deployment guide](09_deployment_guide.md) covers the separately authorized remote and provisioning.
