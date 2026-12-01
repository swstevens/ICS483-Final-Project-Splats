"""Learned front end: SuperPoint + LightGlue via hloc, then the same COLMAP mapper.

Geometric verification, triangulation and bundle adjustment are shared with the
classical front end so only detection / description / matching differ.
"""

from pathlib import Path

from splatbench.sfm.base import SfMResult


class HlocSuperPointLightGlue:
    name = "superpoint_lightglue"

    def __init__(self, cfg: dict):
        self.cfg = cfg

    def run(self, image_dir: Path, image_list: list[str], out_dir: Path) -> SfMResult:
        raise NotImplementedError
