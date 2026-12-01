"""Train 3DGS with the gsplat library (primary trainer).

Likely approach: adapt gsplat's examples/simple_trainer.py, pointing it at our COLMAP
sparse model and train list, and rendering the held-out test poses for evaluation.
"""

from pathlib import Path


def train_gsplat(
    sparse_dir: Path, image_dir: Path, train_list: list[str], out_dir: Path, cfg: dict
) -> Path:
    """Train and return the path to the saved splat (.ply / checkpoint)."""
    raise NotImplementedError
