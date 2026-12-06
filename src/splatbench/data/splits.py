"""Held-out test list and nested training subsets for the view-count ablation."""

from pathlib import Path

IMAGE_EXTS = {".jpg", ".jpeg", ".png"}


def list_images(image_dir: Path) -> list[str]:
    return sorted(p.name for p in image_dir.iterdir() if p.suffix.lower() in IMAGE_EXTS)


def make_splits(names: list[str], test_every: int, fractions: list[float]):
    """Test = every test_every-th image (Mip-NeRF 360 protocol). Train subsets are nested strides."""
    test = names[::test_every]
    train = [n for i, n in enumerate(names) if i % test_every != 0]
    subsets = {}
    for f in fractions:
        stride = round(1 / f)
        assert abs(1 / stride - f) < 1e-6, f"fraction {f} is not 1/integer; stride would be inexact"
        subsets[f] = train[::stride]
    return test, subsets


def write_splits(image_dir: Path, out_dir: Path, test_every: int, fractions: list[float]) -> None:
    names = list_images(image_dir)
    test, subsets = make_splits(names, test_every, fractions)

    # Sanity checks: no test image in training, subsets nested, sizes as expected
    for f, sub in subsets.items():
        assert not set(sub) & set(test), f"test image leaked into train_{f}"
    ordered = [subsets[f] for f in sorted(subsets, reverse=True)]
    for big, small in zip(ordered, ordered[1:], strict=False):
        assert set(small) <= set(big), "subsets are not nested"

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "test.txt").write_text("\n".join(test) + "\n")
    for f, sub in subsets.items():
        (out_dir / f"train_{int(f * 100):03d}.txt").write_text("\n".join(sub) + "\n")
        print(f"train_{int(f * 100):03d}: {len(sub)} images")
    print(f"test: {len(test)} images")