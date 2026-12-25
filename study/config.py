"""Fixed study settings, shared by every step."""
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class StudyConfig:
    """Settings fixed by the approved plan."""

    seed: int = 42
    n_boot: int = 10_000
    first_edition: int = 2016
    last_edition: int = 2023
    env_file: Path = ROOT / ".env"
    data_dir: Path = ROOT / "study_data"
