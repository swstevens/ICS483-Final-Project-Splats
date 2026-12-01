"""YAML config loading."""

from pathlib import Path
from typing import Any

import yaml

from splatbench.paths import CONFIGS


def load_config(name: str | Path) -> dict[str, Any]:
    """Load a YAML config by path or by name relative to ``configs/``."""
    path = Path(name)
    if not path.is_absolute() and not path.exists():
        path = CONFIGS / path
    if path.suffix == "":
        path = path.with_suffix(".yaml")
    with path.open() as f:
        return yaml.safe_load(f)
