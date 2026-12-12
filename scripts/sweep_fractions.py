"""SfM-only sweep: where does each front end break as views get sparse? (garden, no training)"""
import csv
import sys
from pathlib import Path

import numpy as np
import pycolmap

from splatbench.config import load_config
from splatbench.data.splits import list_images
from splatbench.paths import OUTPUTS, ROOT
from splatbench.sfm.registry import get_frontend

SCENE, STRIDES, REPEATS = "mipnerf360_garden", [10, 8, 6, 5, 4, 3], 5
scene_cfg = load_config(f"scenes/{SCENE}")
image_dir = ROOT / scene_cfg["source"]
ref = pycolmap.Reconstruction(ROOT / scene_cfg["reference"])
ref_R = {im.name: im.cam_from_world().rotation.matrix() for im in ref.images.values()}

names = list_images(image_dir)
train = [n for i, n in enumerate(names) if i % 8 != 0]        # same pool as splits.py

def rel_rot_errors(rec):
    """Alignment-free: relative rotation of each camera pair vs the reference, degrees."""
    est = {im.name: im.cam_from_world().rotation.matrix() for im in rec.images.values()}
    ks = sorted(est)
    errs = []
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            d = (est[a] @ est[b].T).T @ (ref_R[a] @ ref_R[b].T)
            errs.append(np.degrees(np.arccos(np.clip((np.trace(d) - 1) / 2, -1, 1))))
    return np.array(errs)

out_csv = ROOT / "results" / "fraction_sweep.csv"
rows = []
for fe_name in ("sift", "superpoint_lightglue"):
    fe = get_frontend(fe_name, load_config(f"frontends/{fe_name}"))
    for k in STRIDES:
        subset = train[::k]
        for rep in range(REPEATS):
            out = OUTPUTS / SCENE / "sweep" / fe_name / f"stride{k:02d}" / f"rep{rep}"
            try:
                res = fe.run(image_dir, subset, out)
                e = rel_rot_errors(pycolmap.Reconstruction(res.sparse_dir))
                row = dict(frontend=fe_name, stride=k, n_images=len(subset), rep=rep,
                           registered=res.num_registered, reproj=res.mean_reproj_error,
                           rel_rot_median=float(np.median(e)),
                           frac_pairs_gt5deg=float((e > 5).mean()), runtime_s=res.runtime_s)
            except RuntimeError as err:                        # no model at all = total failure
                row = dict(frontend=fe_name, stride=k, n_images=len(subset), rep=rep,
                           registered=0, error=str(err))
            rows.append(row)
            print(row, file=sys.stderr, flush=True)
            # rewrite the CSV after every run, so a crash keeps what's done
            keys = sorted({key for r in rows for key in r})
            with out_csv.open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)