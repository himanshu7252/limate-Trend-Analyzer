"""Project configuration and path helpers."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectConfig:
    """Centralized paths used across the project."""

    project_root: Path = Path(__file__).resolve().parents[1]

    @property
    def data_raw_dir(self) -> Path:
        return self.project_root / "data" / "raw"

    @property
    def data_processed_dir(self) -> Path:
        return self.project_root / "data" / "processed"

    @property
    def outputs_figures_dir(self) -> Path:
        return self.project_root / "outputs" / "figures"

    @property
    def outputs_tables_dir(self) -> Path:
        return self.project_root / "outputs" / "tables"

    @property
    def outputs_logs_dir(self) -> Path:
        return self.project_root / "outputs" / "logs"

    @property
    def reports_generated_dir(self) -> Path:
        return self.project_root / "reports" / "generated"

    @property
    def images_dir(self) -> Path:
        return self.project_root / "images"

    def ensure_directories(self) -> None:
        """Create all required output folders if they do not exist."""
        required_dirs = [
            self.data_raw_dir,
            self.data_processed_dir,
            self.outputs_figures_dir,
            self.outputs_tables_dir,
            self.outputs_logs_dir,
            self.reports_generated_dir,
            self.images_dir,
            self.project_root / "models",
            self.project_root / "notebooks",
            self.project_root / "app",
            self.project_root / "docs",
            self.project_root / "src",
            self.project_root / "tests",
        ]
        for directory in required_dirs:
            directory.mkdir(parents=True, exist_ok=True)


DEFAULT_CONFIG = ProjectConfig()
