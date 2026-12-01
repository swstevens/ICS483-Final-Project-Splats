"""Train with nerfstudio's splatfacto (comparison trainer, built on gsplat).

Requires the `nerfstudio` extra, which conflicts with `splat`; likely driven via
`ns-process-data` / `ns-train splatfacto` subprocess calls.
"""

from pathlib import Path


def train_splatfacto(
    sparse_dir: Path, image_dir: Path, train_list: list[str], out_dir: Path, cfg: dict
) -> Path:
    raise NotImplementedError
