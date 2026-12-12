
"""Classical front end: SIFT (DoG + gradient histograms) + NN/ratio test, COLMAP mapper.

 Pipeline (delete DB -> set_random_seed -> extract_features -> match_exhaustive ->
 incremental_mapping) follows the official pycolmap example:
   colmap/colmap @ 4.2.1, python/examples/example.py (BSD-3-Clause)
   https://github.com/colmap/colmap/blob/4.2.1/python/examples/example.py
 Option names/signatures: pycolmap 4.2.1 API, https://colmap.github.io/pycolmap/pycolmap.html
"""

import shutil
import time
from pathlib import Path

import pycolmap

from splatbench.sfm.base import SfMResult


class ColmapSift:
    name = "sift"

    def __init__(self, cfg: dict):
        self.cfg = cfg

    # def run(self, image_dir: Path, image_list: list[str], out_dir: Path) -> SfMResult:
    #     cfg, feat, match = self.cfg, self.cfg["feature"], self.cfg["matching"]
    #     seed = cfg.get("seed", 0)

    #     out_dir = Path(out_dir)
    #     out_dir.mkdir(parents=True, exist_ok=True)
    #     db = out_dir / "database.db"
    #     if db.exists():
    #         db.unlink()  # a stale DB would mix in features from a previous run
    #     sparse = out_dir / "sparse"
    #     shutil.rmtree(sparse, ignore_errors=True)
    #     sparse.mkdir()

    #     pycolmap.set_random_seed(seed)
    #     t0 = time.perf_counter()

    #     # 1. SIFT extraction, only for this subset's images (image_names).
    #     ext = pycolmap.FeatureExtractionOptions()
    #     ext.max_image_size = feat["max_image_size"]
    #     ext.sift.max_num_features = feat["max_num_features"]
    #     ext.sift.domain_size_pooling = feat["domain_size_pooling"]
    #     reader = pycolmap.ImageReaderOptions()
    #     reader.camera_model = cfg["camera_model"]
    #     mode = pycolmap.CameraMode.SINGLE if cfg["single_camera"] else pycolmap.CameraMode.AUTO
    #     pycolmap.extract_features(db, image_dir, image_names=image_list, camera_mode=mode,
    #                               reader_options=reader, extraction_options=ext)

    #     # 2. Matching: nearest neighbour + ratio test (+ cross check), then geometric verification.
    #     mopts = pycolmap.FeatureMatchingOptions()
    #     mopts.sift.max_ratio = match["ratio_test"]
    #     mopts.sift.cross_check = match["cross_check"]
    #     if match["strategy"] == "exhaustive":
    #         pycolmap.match_exhaustive(db, matching_options=mopts)
    #     elif match["strategy"] == "sequential":
    #         pair = pycolmap.SequentialPairingOptions()
    #         pair.overlap = match["overlap"]
    #         pair.loop_detection = match["loop_detection"]
    #         pycolmap.match_sequential(db, matching_options=mopts, pairing_options=pair)
    #     else:
    #         raise ValueError(f"unknown matching strategy {match['strategy']!r}")

    #     # 3. Incremental mapping (shared COLMAP back end).
    #     opts = pycolmap.IncrementalPipelineOptions()
    #     opts.ba_refine_focal_length = cfg["mapper"]["ba_refine_focal_length"]
    #     opts.ba_refine_principal_point = cfg["mapper"]["ba_refine_principal_point"]
    #     opts.random_seed = seed
    #     recs = pycolmap.incremental_mapping(db, image_dir, sparse, options=opts)
    #     runtime = time.perf_counter() - t0
    #     if not recs:
    #         raise RuntimeError(f"COLMAP registered no model for {len(image_list)} images")

    #     # Keep the largest model; COLMAP can split a scene into several.
    #     rec = max(recs.values(), key=lambda r: r.num_reg_images())
    #     model_dir = out_dir / "model"
    #     model_dir.mkdir(exist_ok=True)
    #     rec.write(model_dir)

    #     return SfMResult(
    #         sparse_dir=model_dir,
    #         num_input_images=len(image_list),
    #         num_registered=rec.num_reg_images(),
    #         mean_reproj_error=rec.compute_mean_reprojection_error(),
    #         num_points3d=rec.num_points3D(),
    #         runtime_s=runtime,
    #     )

    
    def run(self, image_dir, image_list, out_dir):
        cfg, feat, match = self.cfg, self.cfg["feature"], self.cfg["matching"]
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        database_path = out_dir / "database.db"
        sfm_path = out_dir / "sparse"

        t0 = time.perf_counter()

        if database_path.exists():
            database_path.unlink()
        pycolmap.set_random_seed(0)

        # 1. SIFT extraction, only for this subset's images (image_names).
        ext = pycolmap.FeatureExtractionOptions()
        ext.max_image_size = feat["max_image_size"]
        ext.sift.max_num_features = feat["max_num_features"]
        ext.sift.domain_size_pooling = feat["domain_size_pooling"]
        ext.num_threads = feat.get("num_threads", -1)    # -1 = all cores
        reader = pycolmap.ImageReaderOptions()
        reader.camera_model = cfg["camera_model"]
        mode = pycolmap.CameraMode.SINGLE if cfg["single_camera"] else pycolmap.CameraMode.AUTO
        pycolmap.extract_features(database_path, image_dir, image_names=image_list, camera_mode=mode,
                                  reader_options=reader, extraction_options=ext)


        pycolmap.match_exhaustive(database_path)

        if sfm_path.exists():
            shutil.rmtree(sfm_path)
        sfm_path.mkdir(exist_ok=True)
        recs = pycolmap.incremental_mapping(database_path, image_dir, sfm_path)
        for idx, rec in recs.items():
            print(idx, rec.summary())

        runtime = time.perf_counter() - t0
        if not recs:
            raise RuntimeError(f"COLMAP registered no model for {len(image_list)} images")


        # Keep the largest model; COLMAP can split a scene into several.
        rec = max(recs.values(), key=lambda r: r.num_reg_images())
        model_dir = out_dir / "model"
        model_dir.mkdir(exist_ok=True)
        rec.write(model_dir)

        return SfMResult(
            sparse_dir=model_dir,
            num_input_images=len(image_list),
            num_registered=rec.num_reg_images(),
            mean_reproj_error=rec.compute_mean_reprojection_error(),
            num_points3d=rec.num_points3D(),
            runtime_s=runtime,
        )
