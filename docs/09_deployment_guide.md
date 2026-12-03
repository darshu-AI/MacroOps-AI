# Streamlit release and deployment guide

Status on 2026-12-03: local developer acceptance is recorded with limitations. Hosted deployment and restart persistence remain unverified. See the [developer UAT report](19_final_uat_report.md).

## Runtime inputs

Use Python 3.11 and the existing root `requirements.txt`, which pins the direct dependencies. The entry point is `app/streamlit_app.py`. Keep the repository structure so project-relative data, configuration, and documentation resolve. The application reads curated tables from `reports/data/analytics.sqlite`, with CSV fallback in `Datasets/processed/`. Dashboard reconciliation and the exception workflow require SQLite. The observed database is about 99 MiB and includes local resolution history.

Use a private, permission-approved provisioning route for the original snapshot or an approved derived release copy. A Git checkout containing only code cannot start the entire P0 application by itself. The Streamlit entry point does not create the curated analytical tables. A fresh runtime requires the provisioned data before launch.

## Prepare and run on an authorized host

1. Prepare a separate clean release workspace. Use an authorized data copy and the original checksums. Keep the working resolution database out of the release.
2. For a host with the original inputs provisioned at the paths in `configs/paths.yaml`, run `python scripts/validate_raw_data.py`, `python scripts/build_curated_data.py`, then `python scripts/validate_curated_data.py`. On a host provisioned with approved derived artifacts only, verify those artifacts against the release manifest agreed with the data owner. Raw preflight and the full reproducibility tests require source access.
3. Install through `python -m pip install -r requirements.txt`. For a local smoke test run:

   ```powershell
   python -m streamlit run .\app\streamlit_app.py --server.address 127.0.0.1 --server.port 8501
   ```

4. For authorized Streamlit Community Cloud delivery, set the entry point and Python version in the deployment settings. Provision approved data before smoke testing. Community Cloud deploys from Git and this workspace has no distribution approval for the data. No private side-loading mechanism has been configured or validated for that host. An authorized private host with a provisioned writable volume is the practical release option pending a data decision. Deliver an approved release SQLite copy through a private transfer channel into the volume mapped to `reports/data/analytics.sqlite`, or stage approved originals privately and build there. Give the Streamlit service account write access to that directory, keep backups outside Git, and test save, refresh and restart on an isolated copy.

## Groq and persistence

The adapter uses `os.getenv` for the three `MACROOPS_LLM_*` values. Set those directly in the host environment when available. Streamlit's documentation describes top-level secrets becoming environment variables when secrets are loaded. This app does not explicitly read `st.secrets`, so confirm availability in the worker without printing values. Never assume grouped TOML secrets reach the adapter. See [Streamlit secrets management](https://docs.streamlit.io/develop/concepts/connections/secrets-management) and [deployment settings](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management).

Use `https://api.groq.com/openai/v1`, `openai/gpt-oss-20b` and an authorized key. The tracked [.env template](../.env.example) must contain placeholders only. Review data handling and no-cost usage before enabling external requests. Offline fallback remains available.

The resolution workflow writes to SQLite. Use a private, writable persistent volume, treat multi-instance sharing as a separate engineering decision, and prove that a test status and note survive a process and host restart before claiming durability. Container filesystem persistence is unverified.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Missing curated table or reconciliation error | Confirm the authorized data build or provisioned SQLite file and the configured path. |
| Exception saves fail | Verify the SQLite location is writable and the host has storage available. Test with an isolated authorized copy. |
| Fallback mode | Verify variable presence, configured model, outbound access and approved provider limits. Fallback mode alone does not establish an API error. |
| First exception question is slow | Detection builds the snapshot view on first use. Inspect cold and warm latency separately. |
| Incompatible imports | Use the pinned dependencies with Python 3.11 and the same project root. |

## GitHub handoff

GitHub connector authentication was available in this session. Target repository access and hosting authorization remain pending. After owner approval, prepare a reviewed release branch with the required app and dependencies and exclude restricted inputs, working DB, screenshots with unapproved content, and private brief. In a normal PowerShell session, use `git status --short`, inspect `git diff --cached --name-only` and `git diff --cached` before each commit, then add the authorized private remote with `git remote add origin <approved-private-url>`. Use `git push -u origin main` only after explicit authorization and final review of the full commit history. Publish a hosted URL only after smoke and persistence checks.
