
import numpy as np, pycolmap, matplotlib.pyplot as plt

ref = pycolmap.Reconstruction("data/raw/mipnerf360/garden/sparse/0")
R = {im.name: im for im in ref.images.values()}
C = np.array([im.projection_center() for im in ref.images.values()])
ext = np.median(np.linalg.norm(C - C.mean(0), axis=1))
# top-down plane: the two directions the reference orbit spreads most along
_, _, Vt = np.linalg.svd(C - C.mean(0)); P = Vt[:2].T

def rot_err(a, b):
    return np.degrees(np.arccos(np.clip((np.trace(a.T @ b) - 1) / 2, -1, 1)))

fig, axes = plt.subplots(1, 2, figsize=(10, 5), sharex=True, sharey=True)
for ax, (fe, sub) in zip(axes, [("sift", "sfm/model"), ("superpoint_lightglue", "sfm/sfm")]):
    rec = pycolmap.Reconstruction(f"outputs/mipnerf360_garden/{fe}/frac_010/{sub}")
    rec.transform(pycolmap.align_reconstructions_via_proj_centers(rec, ref, max_proj_center_error=0.05 * ext))
    ax.scatter(*((C - C.mean(0)) @ P).T, s=6, c="lightgray", label="reference (all 185)")
    for im in rec.images.values():
        e = rot_err(im.cam_from_world().rotation.matrix(), R[im.name].cam_from_world().rotation.matrix())
        xy_est = (im.projection_center() - C.mean(0)) @ P
        xy_ref = (R[im.name].projection_center() - C.mean(0)) @ P
        color = "tab:green" if e < 5 else ("tab:orange" if e < 60 else "tab:red")
        ax.plot(*np.c_[xy_ref, xy_est], color=color, lw=0.8)        # line: true → estimated
        ax.scatter(*xy_est, color=color, s=25, zorder=3)
    ax.set_title(f"{fe}, 10% (17 images)"); ax.set_aspect("equal")
axes[0].legend(loc="lower left", fontsize=8)
fig.suptitle("Estimated vs reference camera positions (green <5°, orange 5–60°, red >60° rotation error)")
fig.tight_layout(); fig.savefig("results/garden_frac010_cameras.png", dpi=200)