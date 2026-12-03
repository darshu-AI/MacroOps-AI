"""Project path resolution.

Output directories are created only under docs/, reports/ and Datasets/processed/.
The raw dataset directory is never created, moved or written by this module.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config import find_project_root, load_paths_config


@dataclass(frozen=True)
class ProjectPaths:
    root: Path
    raw_dir: Path
    processed_dir: Path
    reports_stage1_dir: Path
    docs_data_dir: Path
    manifest_path: Path
    analytics_db: Path
    raw_files: dict[str, str]

    @classmethod
    def from_config(cls, root: Path | None = None) -> "ProjectPaths":
        project_root = root.resolve() if root is not None else find_project_root()
        config: dict[str, Any] = load_paths_config(project_root)

        def resolve(key: str) -> Path:
            value = config[key]
            path = Path(value)
            return path if path.is_absolute() else project_root / path

        return cls(
            root=project_root,
            raw_dir=resolve("raw_dir"),
            processed_dir=resolve("processed_dir"),
            reports_stage1_dir=resolve("reports_stage1_dir"),
            docs_data_dir=resolve("docs_data_dir"),
            manifest_path=resolve("manifest_path"),
            analytics_db=resolve("analytics_db"),
            raw_files=dict(config["raw_files"]),
        )

    def report_path(self, path: Path) -> str:
        """Store project files relative to the checkout, with portable separators."""
        return path.relative_to(self.root).as_posix()

    def raw_path(self, dataset: str) -> Path:
        return self.raw_dir / self.raw_files[dataset]

    def curated_path(self, dataset: str) -> Path:
        return self.processed_dir / f"{dataset}_curated.csv"

    def ensure_output_dirs(self) -> None:
        for directory in (
            self.processed_dir,
            self.reports_stage1_dir,
            self.docs_data_dir,
            self.analytics_db.parent,
        ):
            directory.mkdir(parents=True, exist_ok=True)
