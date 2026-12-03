# Implementation Reference

Condensed from planning sessions (2026-12-01/03). One section per piece, in build order.
Line numbers are from each repo's `main` at the time and may shift; search by function name.

**Repos**
- gsplat: https://github.com/nerfstudio-project/gsplat (clone into `third_party/gsplat`, checked out at the installed version)
- COLMAP / pycolmap: https://github.com/colmap/colmap
- hloc: https://github.com/cvg/Hierarchical-Localization
- 3DGS (original): https://github.com/graphdeco-inria/gaussian-splatting
- nerfstudio: https://github.com/nerfstudio-project/nerfstudio
- my repo: https://github.com/swstevens/ics635-whale-boat-detection

**Build order:** Mip-NeRF 360 (garden) → 1 Splits → 2 SIFT front end → 3 Splat training → 4 Evaluation → learned front end → my own captures (+ frame extraction).

---

## 0. gsplat's data format (read first)

`gsplat/examples/datasets/colmap.py`: `Parser`, `Dataset`

```
<data_dir>/
  images/      full-res frames SfM ran on
  images_4/    optional; auto-created for --data_factor 4
  sparse/0/    COLMAP model (cameras, images, points3D)
```

- `Parser` keeps only **registered** images, sorted by filename (~line 197).
- `Dataset`'s test split is `indices % test_every == 0` over those images (~line 459). **This must be replaced** with my own filename lists (see 1 and 3).
- `Parser` undistorts `OPENCV` cameras itself, so **don't** run COLMAP's `image_undistorter`.

---

## 1. Splits: `src/splatbench/data/splits.py`

| Reference | Location | Take |
|---|---|---|
| gsplat `examples/datasets/colmap.py` | `Parser` sort, `Dataset` indices | The every-8th rule, starting at index 0 |
| whale-boat `src/whaleboat/data.py` | `make_split()` (~138) | Function shape: seeded → `{'test': [...], 'train_100': [...]}` of names |
| whale-boat `src/whaleboat/data.py` | assertion (~154) | Leakage check |
| whale-boat `src/whaleboat/data.py` | `describe_split()` (~172) | Print counts |

**Rules**
- Test = every 8th of **all** frames by sorted filename, fixed once per scene. For Mip-NeRF 360 this equals the standard test set.
- Drop random/stratified/grouped splitting; frames are ordered views, not independent samples.
- Ablation subsets are **nested** (10% ⊂ 50% ⊂ 100%) and **evenly spaced**, never random.
- Assert: no test name in any train list; each smaller subset is contained in the larger one.
- Output: `data/splits/<scene>/{test,train_100,train_050,train_010}.txt`.

---

## 2. SIFT front end: `src/splatbench/sfm/colmap_sift.py`

| Reference | Location | Take |
|---|---|---|
| colmap `python/examples/example.py` | `run()` | Template: `set_random_seed(0)` → `extract_features` → `match_exhaustive` → `incremental_mapping` |
| pycolmap `src/pycolmap/pipeline/extract_features.cc` | ~61 | Args: `image_names=[...]`, `camera_mode`, `reader_options` (camera model `OPENCV`), `extraction_options` |
| pycolmap `src/pycolmap/pipeline/match_features.cc` | — | `matching_options` (ratio, cross-check), `verification_options` (RANSAC), `pairing_options` |
| hloc `hloc/reconstruction.py` | `run_reconstruction()` (~93) | Keep the **largest** model and move it to `sparse/0` |
| 3DGS `convert.py` | ~35–62 | COLMAP settings the 3DGS paper used (single camera, exhaustive, mapper tolerance) |

**Rules**
- SfM input = the training subset **plus** the test images, so test views get poses.
- Exhaustive matching for both front ends (hloc has no sequential pairing).
- Do **not** use Mip-NeRF 360's shipped `sparse/`; keep it only as a pose reference.
- Record: number of models, images in the largest, total images input.
- Return an `SfMResult` (`sfm/base.py`).

*Learned front end later:* hloc `pipeline_SfM.ipynb`, with `extract_features.confs["superpoint_max"]` and `match_features.confs["superpoint+lightglue"]`, feeding the same `reconstruction.py`.

---

## 3. Splat training: gsplat `examples/simple_trainer.py`

| Reference | Location | Take |
|---|---|---|
| `Config` | ~79 | All flags `splat.yaml` maps to: `max_steps`, `sh_degree`, `data_factor`, `ssim_lambda`, `lpips_net`, `eval_steps`, `save_ply`, `normalize_world_space` (~104) |
| `Runner.__init__` | ~450–463 | Where `Parser`/`Dataset` are created; **insert the filename split here** |
| `create_splats_with_optimizers()` | ~292 | `init_type="sfm"`: Gaussians start at the SfM points |
| `Runner.train()` | ~801 | Read only (L1 blended with SSIM, checkpoints) |
| `gsplat/strategy/default.py` | ~99–109 | Densification defaults: `grow_grad2d=0.0002`, `prune_opa=0.005`, refine 500→15k every 100, reset every 3000 |
| 3DGS `arguments/__init__.py` | — | Original hyperparameters, to cite |
| nerfstudio `models/splatfacto.py` | `SplatfactoModelConfig` (~85) | Comparator defaults (different from gsplat's) |
| whale-boat `notebooks/train_chip_classifier.ipynb` | `run_info` JSON dump | Save the config + run details next to the results |
| gsplat `examples/benchmarks/basic.sh` | — | Exact command/flags for the Mip-NeRF 360 sanity run |

**Rules**
- Only changes to the reference trainer: data split + paths. Everything else is flags. One sentence in the report.
- Identical flags for every run. Out of memory on the 2070 Super → `--packed`, never different settings.
- splatfacto has its own defaults (densify `0.0008`, prune `0.1`), so it is a second trainer held fixed across its own runs, not "the same settings". It's optional; drop it if short on time.
- `normalize_world_space=True` rescales poses, which matters only when comparing poses to the reference model.

---

## 4. Evaluation: `src/splatbench/eval/`

| Reference | Location | Take |
|---|---|---|
| gsplat `simple_trainer.py` `Runner.eval()` | ~1211–1300 | PSNR/SSIM/LPIPS on the test split → `stats/val_step*.json` |
| gsplat metric setup | ~610–625 | torchmetrics `PeakSignalNoiseRatio(data_range=1.0)`, `StructuralSimilarityIndexMeasure`, LPIPS (`alex` default) |
| pycolmap `src/pycolmap/scene/reconstruction.cc` | — | `num_reg_images()`, `compute_mean_reprojection_error()`, `num_points3D()`, `compute_mean_track_length()`, `summary()` |
| 3DGS `metrics.py` | `readImages()`, `evaluate()` | Metrics from `renders/` + `gt/` folders: **one implementation for gsplat and splatfacto** |
| nerfstudio `nerfstudio/scripts/eval.py` | `ns-eval` | splatfacto's own metrics (not directly comparable) |
| whale-boat `src/whaleboat/evaluate.py` | `group_bootstrap()` (~93) | 95% CIs by resampling test views |
| whale-boat `notebooks/evaluate_models.ipynb` | — | Results-table pattern → `viz/plots.py` |

**Rules**
- **Save per-view metrics.** gsplat saves only the mean (~1284); dump the per-view lists first.
- Compare methods only on test views **registered by both**.
- Always report registration % next to PSNR/SSIM/LPIPS, and reprojection error next to point count. Neither number means much alone.
- Ignore `cc_*` (colour-corrected) metrics; report plain `psnr`/`ssim`/`lpips`.
- LPIPS backbone: `alex` (gsplat default). State it in the report.
- gsplat saves ground truth and render **side by side** (`canvas`); split them for the `metrics.py` pattern.

---

## Results to record per run

`outputs/<scene>/<frontend>/frac_XXX/`
- `config.yaml`: copy of the configs used
- SfM: images input, registered, % registered, number of models, mean reprojection error, 3D points, mean track length, runtime
- Splat: per-view and mean PSNR/SSIM/LPIPS, number of Gaussians, training time, GPU
