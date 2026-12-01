# casual-splat-bench

**Classical vs. Learned Feature Matching for Gaussian Splatting from Casual Captures** (ICS 483 final project).

Compares two SfM front ends feeding 3D Gaussian Splatting on casual phone captures, with a view-count ablation:

| Stage | Classical | Learned |
|---|---|---|
| Detect / describe | SIFT | SuperPoint |
| Match | NN + ratio test | LightGlue |
| Verify, triangulate, BA | COLMAP (shared) | COLMAP (shared) |

Splats are trained with **gsplat** (primary) and **nerfstudio splatfacto** (comparator) using the fixed settings in `configs/splat.yaml`.

## Setup

Requires [uv](https://docs.astral.sh/uv/), an NVIDIA GPU + CUDA 12.x driver, and `ffmpeg` for frame extraction.

```bash
uv sync                                   # core: pycolmap, opencv, CLI
uv sync --extra learned --extra splat --extra metrics   # full pipeline
uv run pytest
uv run splatbench --help
```

- torch comes from the CUDA 12.4 index (`[tool.uv.sources]` in `pyproject.toml`); change it for Colab/CPU.
- `nerfstudio` pins its own torch/gsplat and is declared as conflicting with `splat`. Use a separate env: `uv sync --extra nerfstudio --extra metrics`.
- gsplat compiles CUDA kernels on first use unless you install a prebuilt wheel (see https://docs.gsplat.studio/).

## Layout

```
configs/
  frontends/          sift.yaml, superpoint_lightglue.yaml
  scenes/             one yaml per scene (_template.yaml, mipnerf360_garden.yaml)
  splat.yaml          training settings, fixed across runs
  ablation.yaml       fractions 100/50/10%, test_every=8
data/
  raw/                original captures (gitignored)
  frames/             extracted frames (gitignored)
  splits/             test + train_{100,050,010} lists (versioned)
outputs/<scene>/<frontend>/frac_XXX/{sfm,splat,eval}   (gitignored)
src/splatbench/
  data/               frame extraction, splits
  sfm/                colmap_sift.py, hloc_learned.py, shared SfMResult interface
  splat/              gsplat + splatfacto trainers
  eval/               PSNR/SSIM/LPIPS, registration %, reprojection error
  viz/                report figures
  cli.py              `splatbench extract|split|sfm|train|evaluate`
scripts/              run_all.sh (overnight sweep), download_mipnerf360.sh
docs/                 proposal.pdf, references.md, references.bib
report/               CVPR LaTeX report
```

## Pipeline

```bash
uv run splatbench extract <scene>
uv run splatbench split <scene>
uv run splatbench sfm <scene> --frontend sift --fraction 0.5
uv run splatbench train <scene> --frontend sift --fraction 0.5
uv run splatbench evaluate <scene> --frontend sift --fraction 0.5
```

All commands are stubs for now.

## Open decisions

- How to get poses for held-out test views (see `src/splatbench/eval/test_poses.py`).
- LPIPS backbone (alex vs. vgg) and downscale factor: match Meza et al. [1].
- Sequential vs. exhaustive matching for casual videos.

See `docs/references.md` for papers.
