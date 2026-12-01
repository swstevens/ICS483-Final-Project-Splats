"""Shared interface so the classical and learned front ends are interchangeable."""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass
class SfMResult:
    sparse_dir: Path  # COLMAP model directory (consumed by the splat trainers)
    num_input_images: int
    num_registered: int
    mean_reproj_error: float
    num_points3d: int
    runtime_s: float


class FrontEnd(Protocol):
    name: str

    def run(self, image_dir: Path, image_list: list[str], out_dir: Path) -> SfMResult: ...
