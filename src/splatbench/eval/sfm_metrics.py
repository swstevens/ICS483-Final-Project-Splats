"""Front-end metrics: % images registered, mean reprojection error, #3D points, track length."""

from pathlib import Path


def sfm_stats(sparse_dir: Path, num_input_images: int) -> dict[str, float]:
    raise NotImplementedError
