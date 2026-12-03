"""Exception rule configuration (provisional defaults).

Rule thresholds come from configs/exceptions.yaml. Every threshold is
provisional because business rule B-09 (exception thresholds and escalation
rules) is unresolved in Stage 1. Loading the config never modifies data.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from macroops.paths import ProjectPaths

DEFAULT_CONFIG_PATH = ProjectPaths.from_config().root / "configs" / "exceptions.yaml"


def load_exception_rules(path: Path | None = None) -> dict[str, Any]:
    """Load exception rule configuration from YAML."""
    config_path = path or DEFAULT_CONFIG_PATH
    with config_path.open("r", encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    if not isinstance(config, dict) or "exception_rules" not in config:
        raise ValueError(f"Invalid exception rules config: {config_path}")
    return config
