"""Learned front end: SuperPoint + LightGlue via hloc, then the same COLMAP mapper.

Geometric verification, triangulation and bundle adjustment are shared with the
classical front end so only detection / description / matching differ.
"""

import copy
import time
from pathlib import Path

import pycolmap
from hloc import extract_features, match_features, pairs_from_exhaustive, reconstruction

from splatbench.sfm.base import SfMResult


class HlocSuperPointLightGlue:
    name = "superpoint_lightglue"

    def __init__(self, cfg: dict):
        self.cfg = cfg

    def run(self, image_dir: Path, image_list: list[str], out_dir: Path) -> SfMResult:
        cfg, feat, match = self.cfg, self.cfg["feature"], self.cfg["matching"]
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        for f in ("features.h5", "matches.h5"):
            (out_dir / f).unlink(missing_ok=True)   # hloc would reuse stale features otherwise
        pycolmap.set_random_seed(0)
        t0 = time.perf_counter()
        sfm_pairs = out_dir / "pairs-sfm.txt"
        sfm_dir = out_dir / "sfm"
        features = out_dir / "features.h5"
        matches = out_dir / "matches.h5"
        # Start from the hloc preset, then apply the yaml's values (deepcopy: confs is shared
        # module state, editing it in place would change the preset for later calls).
        feature_conf = copy.deepcopy(extract_features.confs[feat["hloc_conf"]])
        feature_conf["model"]["max_keypoints"] = feat["max_keypoints"]
        feature_conf["preprocessing"]["resize_max"] = feat["resize_max"]
        matcher_conf = copy.deepcopy(match_features.confs[match["hloc_conf"]])

        extract_features.main(feature_conf, image_dir, image_list=image_list, feature_path=features)
        pairs_from_exhaustive.main(sfm_pairs, image_list=image_list)
        match_features.main(matcher_conf, sfm_pairs, features=features, matches=matches)

        model = reconstruction.main(
            sfm_dir, image_dir, sfm_pairs, features, matches, image_list=image_list,
            camera_mode=pycolmap.CameraMode.SINGLE,
            image_options={"camera_model": cfg["camera_model"]},
        )

        runtime = time.perf_counter() - t0
        if model is None:
            raise RuntimeError(f"hloc registered no model for {len(image_list)} images")
        return SfMResult(
            sparse_dir=sfm_dir,
            num_input_images=len(image_list),
            num_registered=model.num_reg_images(),
            mean_reproj_error=model.compute_mean_reprojection_error(),
            num_points3d=model.num_points3D(),
            runtime_s=runtime,
        )
