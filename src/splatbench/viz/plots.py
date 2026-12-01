"""Report figures."""

from pathlib import Path


def plot_ablation(results_csv: Path, out_path: Path, metric: str = "psnr") -> None:
    """Metric vs. training-view fraction, one line per front end, one panel per scene."""
    raise NotImplementedError
