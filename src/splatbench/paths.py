"""Canonical project paths. Everything else should build paths from here."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIGS = ROOT / "configs"
DATA = ROOT / "data"
RAW = DATA / "raw"  # original phone videos / photos, one folder per scene
FRAMES = DATA / "frames"  # extracted, downsampled frames, one folder per scene
SPLITS = DATA / "splits"  # train/test + ablation frame lists
OUTPUTS = ROOT / "outputs"  # <scene>/<frontend>/<fraction>/{sfm,splat,eval}


def run_dir(scene: str, frontend: str, fraction: float) -> Path:
    """Output directory for one (scene, front end, view fraction) run."""
    return OUTPUTS / scene / frontend / f"frac_{int(fraction * 100):03d}"
