"""Held-out test views and view-count ablation subsets.

Test views are fixed per scene (every ``test_every``-th frame, Mip-NeRF 360 convention)
and are excluded from every training fraction so metrics stay comparable.
"""

from pathlib import Path

FRACTIONS = (1.0, 0.5, 0.1)


def make_splits(
    frames: list[Path], test_every: int = 8, fractions: tuple[float, ...] = FRACTIONS, seed: int = 0
) -> dict[str, list[str]]:
    """Return {"test": [...], "train_100": [...], "train_050": [...], "train_010": [...]}.

    TODO: decide uniform-stride vs. random subsampling for the ablation fractions.
    """
    raise NotImplementedError
