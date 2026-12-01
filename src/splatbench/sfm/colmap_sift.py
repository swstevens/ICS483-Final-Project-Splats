"""Classical front end: SIFT (DoG + gradient histograms) + NN/ratio test, COLMAP mapper.

Implemented with pycolmap: extract_features -> match_exhaustive/sequential -> incremental_mapping.
"""

from pathlib import Path

from splatbench.sfm.base import SfMResult


class ColmapSift:
    name = "sift"

    def __init__(self, cfg: dict):
        self.cfg = cfg

    def run(self, image_dir: Path, image_list: list[str], out_dir: Path) -> SfMResult:
        raise NotImplementedError
