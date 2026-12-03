"""Configuration loading for the Stage 1 data foundation."""

from pathlib import Path
from typing import Any

import yaml


def find_project_root(start: Path | None = None) -> Path:
    """Find the project root by locating configs/paths.yaml."""
    base = (start if start is not None else Path(__file__).parent).resolve()
    candidates = [base, *base.parents]
    for candidate in candidates:
        if (candidate / "configs" / "paths.yaml").is_file():
            return candidate
    raise FileNotFoundError(f"Could not locate configs/paths.yaml from {base}")


def load_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML file safely."""
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"Expected a YAML mapping in {path}")
    return data


def load_paths_config(root: Path | None = None) -> dict[str, Any]:
    """Load configs/paths.yaml from the project root."""
    project_root = root or find_project_root()
    return load_yaml(project_root / "configs" / "paths.yaml")
