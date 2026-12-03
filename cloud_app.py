from pathlib import Path
import shutil
import runpy

root = Path(__file__).resolve().parent
source = root / "deployment" / "analytics.sqlite"
target = root / "reports" / "data" / "analytics.sqlite"

if not target.exists():
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)

runpy.run_path(
    str(root / "app" / "streamlit_app.py"),
    run_name="__main__"
)
