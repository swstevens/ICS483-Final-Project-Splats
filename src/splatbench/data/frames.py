"""Frame extraction from casual phone captures."""

from pathlib import Path


def extract_frames(
    video: Path, out_dir: Path, fps: float = 2.0, max_side: int = 1600
) -> list[Path]:
    """Sample frames from a video at ``fps`` and resize so the long side is ``max_side``.

    TODO: optionally drop blurry frames (variance of Laplacian) before SfM.
    """
    raise NotImplementedError
