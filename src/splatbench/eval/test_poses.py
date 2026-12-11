"""Test-view poses via Sim(3) alignment to a reference model (decision: option 3).

The SfM model (training images only) is aligned to the reference reconstruction with a
similarity transform fitted on shared camera centres; held-out test images are then added
with their reference poses, so train and test cameras share one frame.
API: pycolmap 4.2.1 (align_reconstructions_via_proj_centers, Reconstruction.transform,
add_image_with_trivial_frame), https://colmap.github.io/pycolmap/pycolmap.html
"""

import pycolmap
import numpy as np
from pathlib import Path




def add_test_poses(sfm_dir: Path, ref_dir: Path, test_names: list[str], out_dir: Path,
                   max_err_frac: float = 0.05) -> dict:
    sfm = pycolmap.Reconstruction(sfm_dir)
    ref = pycolmap.Reconstruction(ref_dir)
    ref_by_name = {im.name: im for im in ref.images.values()}

    # Inlier threshold relative to scene size (the reference's units are arbitrary).
    centers = np.array([im.projection_center() for im in ref.images.values()])
    extent = float(np.median(np.linalg.norm(centers - centers.mean(0), axis=1)))

    sim = pycolmap.align_reconstructions_via_proj_centers(
        sfm, ref, max_proj_center_error=max_err_frac * extent)
    if sim is None:
        raise RuntimeError(f"could not align {sfm_dir} to {ref_dir}")
    sfm.transform(sim)  # SfM model now lives in the reference frame

    err = np.array([np.linalg.norm(im.projection_center()
                                   - ref_by_name[im.name].projection_center())
                    for im in sfm.images.values()]) / extent

    # Add held-out images with reference poses (pycolmap 4.x: pose lives on the frame).
    cam_id = next(iter(sfm.cameras))
    next_id = max(sfm.images) + 1
    for i, name in enumerate(test_names):
        im = pycolmap.Image(name=name, camera_id=cam_id, image_id=next_id + i)
        sfm.add_image_with_trivial_frame(im)
        sfm.frame(im.image_id).rig_from_world = ref_by_name[name].cam_from_world()
        sfm.register_frame(im.image_id)

    out_dir.mkdir(parents=True, exist_ok=True)
    sfm.write(out_dir)
    return {"sim3_scale": float(sim.scale),
            "align_err_median": float(np.median(err)),  # fraction of scene extent
            "align_err_max": float(err.max())}
