# Results: working notes

Central place to review and discuss results. Compiled 2026-12-12 from `results/*.csv`,
`outputs/*/…/metrics.json` and the analyses run during the sessions. This file holds the
numbers and the interpretations we've discussed, not report prose.

**Status:** all 24 runs done (garden + 3 phone scenes × 2 front ends × 3 fractions).
No more training planned.

---

## 1. Setup at a glance

| | |
|---|---|
| Front ends | **SIFT** (pycolmap/COLMAP, 8192 kpts) vs **SP+LG** (SuperPoint 4096 kpts + LightGlue, via hloc) |
| Shared | 1600 px extraction, exhaustive pairs, COLMAP incremental mapper, OPENCV camera, shared intrinsics |
| Views | 100 / 50 / 10% of training images (nested strides 1/2/10); test = every 8th image |
| Test poses | Training SfM → Sim(3) to reference → test cameras inserted with reference poses |
| Splatting | gsplat 1.5.3 `simple_trainer`, 30k iterations, data factor 4, LPIPS-VGG |
| Hardware | A100 20 GB vGPU slice (portal); laptop for the SIFT sweep |
| Runs | One run per configuration (no repeats) |

### Scenes

| Scene | Source | Frames | Train 100/50/10% | Test | Train res. | Notes |
|---|---|---|---|---|---|---|
| Garden | Mip-NeRF 360 | 185 (5187×3361) | 161 / 81 / 17 | 24 | ~1297×840 | reference = dataset COLMAP model |
| Phone-easy | iPhone 13, outdoor | 164 | 143 / 72 / 15 | 21 | 960×540 | full loop |
| Phone-medium | iPhone 13, garage (dim), plant | 170 | 148 / 74 / 15 | 22 | 960×540 | 8 blurry frames flagged |
| Phone-hard | iPhone 13, bedroom: duvet + pie dish | 168 | 147 / 74 / 15 | 21 | 960×540 | semi-repeating pattern, reflective dish |

Phone captures: 4K30 H.264, ~165 s, 1×, AE/AF lock; extracted at 1 fps (3840×2160).

### Phone reference quality (`outputs/phone_*/reference/agreement.json`)

Both front ends run on **all** frames, learned model aligned to SIFT; camera-centre disagreement as % of scene extent.

| Scene | Registered (SIFT / SP+LG) | Agreement median | Agreement max | Within 5% |
|---|---|---|---|---|
| Phone-easy | 164 / 164 | 0.029% | 0.070% | 100% |
| Phone-medium | 170 / 170 | 0.087% | 0.217% | 100% |
| Phone-hard | 168 / 168 | 0.045% | 0.106% | 100% |

All three references are solid.

---

## 2. Main results (all 24 runs)

PSNR (dB) / SSIM / LPIPS. **Bold** = better front end for that scene and fraction.

| Scene | Front end | 10% | 50% | 100% |
|---|---|---|---|---|
| Garden | SIFT | **19.18** / .490 / .330 | **26.32** / .837 / .124 | **27.59** / .864 / .103 |
| | SP+LG | 13.38 / .203 / .590 | 26.04 / .806 / .131 | 26.39 / .809 / .119 |
| Phone-easy | SIFT | 15.53 / .185 / .469 | **29.04** / .907 / .083 | **30.19** / .928 / .072 |
| | SP+LG | **19.42** / .416 / .263 | 28.09 / .886 / .090 | 29.54 / .914 / .078 |
| Phone-medium | SIFT | **20.21** / .740 / .335 | 29.21 / .947 / .126 | **30.05** / .953 / .117 |
| | SP+LG | 18.89 / .605 / .352 | **29.33** / .931 / .127 | 27.98 / .919 / .129 |
| Phone-hard | SIFT | **22.26** / .710 / .177 | **30.91** / .946 / .064 | **33.94** / .972 / .052 |
| | SP+LG | 21.25 / .609 / .186 | 25.53 / .813 / .095 | 29.31 / .922 / .066 |

### SIFT lead in PSNR (positive = SIFT better)

| Scene | 10% | 50% | 100% |
|---|---|---|---|
| Garden | +5.8 | +0.3 | +1.2 |
| Phone-easy | **−3.9** | +1.0 | +0.7 |
| Phone-medium | +1.3 | −0.1 (tie) | +2.1 |
| Phone-hard | +1.0 | **+5.4** | **+4.6** |

### Cost of fewer views (PSNR drop)

| Scene | Front end | 100→50% | 50→10% |
|---|---|---|---|
| Garden | SIFT / SP+LG | 1.3 / 0.3 | 7.1 / 12.7 |
| Phone-easy | SIFT / SP+LG | 1.2 / 1.5 | 13.5 / 8.7 |
| Phone-medium | SIFT / SP+LG | 0.8 / −1.4* | 9.0 / 10.4 |
| Phone-hard | SIFT / SP+LG | 3.0 / 3.8 | 8.7 / 4.3 |

\* SP+LG medium got *better* going 100→50% (floater in the 100% run, §5.4).

---

## 3. SfM statistics

| Scene | Views | Registered (SIFT / SP+LG) | Reproj. err px (SIFT / SP+LG) | 3D points k (SIFT / SP+LG) | Align. err median % (SIFT / SP+LG) |
|---|---|---|---|---|---|
| Garden | 10% | 17/17 · 17/17 | 0.95 / 1.25 | 4.1 / 4.6 | 0.057 / **71.0** (fold) |
| | 50% | 81/81 · 81/81 | 1.14 / 1.46 | 64.2 / 50.3 | 0.027 / 0.042 |
| | 100% | 161/161 · 161/161 | 1.21 / 1.51 | 146.0 / 93.1 | 0.023 / 0.040 |
| Phone-easy | 10% | **8/15** · 15/15 | 0.73 / 1.25 | 0.5 / 5.3 | 0.110 / 0.152 |
| | 50% | 72/72 · 72/72 | 0.83 / 1.43 | 64.9 / 42.0 | 0.018 / 0.037 |
| | 100% | 143/143 · 143/143 | 0.82 / 1.48 | 157.3 / 71.9 | 0.008 / 0.030 |
| Phone-medium | 10% | 14/15 · 15/15 | 0.96 / 1.27 | 1.2 / 4.9 | 0.147 / 0.258 |
| | 50% | 74/74 · 74/74 | 1.06 / 1.47 | 29.4 / 32.4 | 0.030 / 0.115 |
| | 100% | 148/148 · 148/148 | 1.10 / 1.53 | 58.4 / 60.5 | 0.012 / 0.086 |
| Phone-hard | 10% | 15/15 · 15/15 | 0.86 / 1.33 | 3.2 / 8.5 | 0.070 / 0.058 |
| | 50% | 74/74 · 74/74 | 0.93 / 1.47 | 80.6 / 29.0 | 0.015 / 0.043 |
| | 100% | 147/147 · 147/147 | 0.96 / 1.48 | 120.3 / 43.2 | 0.012 / 0.036 |

Patterns:
- **SP+LG reprojection error is higher in every run** (1.25–1.53 px vs 0.73–1.21 px).
- **SIFT alignment error is lower in 11 of 12 cases** (1.5–7× at 50–100%); the exception is hard 10%.
- **SP+LG point clouds are sparser at 50–100%** on garden, easy and hard (hard 100%: 43k vs 120k); medium is about equal.
- At 10% SP+LG triangulates *more* points than SIFT (it finds matches across wider gaps).

---

## 4. Comparison with Meza et al. (garden, 100% views)

| | Meza et al. | Ours | Δ |
|---|---|---|---|
| SIFT (COLMAP, 8192 kpts) | 27.71 (Tab. 3) | 27.59 | −0.12 |
| SIFT + LightGlue (8192) | 27.62 (Tab. 5) | — | |
| SuperPoint + LightGlue (4096) | 27.58 (Tab. 5) | 26.39 | **−1.19** |

- **SIFT baseline reproduced** within ~0.1 dB despite a different splat back end (they use Mip-Splatting; we use 3DGS).
- **SP+LG gap of 1.2 dB is unexplained.** Leading hypothesis: keypoint localization precision (reproj. 1.51 vs 1.21 px).
  §5.2 suggests much of it is test-pose precision. Settings comparison against their repo is in the backlog (not done).
- Their ablation varies **keypoints per image** with all views; ours varies **number of views**. They don't test sparse views.
- Their numbers come from the arXiv HTML v2. **Verify against the PDF.**

---

## 5. Analyses

### 5.1 Garden 10%: the SP+LG fold

Alignment-free check (pairwise relative rotation vs reference, 17 cameras → 136 pairs):

| | Median rel. rotation error | Pairs > 5° |
|---|---|---|
| SIFT | 0.07° | 0 / 136 |
| SP+LG | 46° | 99 / 136 |

Per camera, SP+LG: 7 correct, **8 rigidly rotated ~46°** as a group (the "fold"), 2 near-empty at ~110°.
Figure: `results/garden_frac010_cameras.png`.

Literature terms: ambiguous / duplicate structure, "doppelgangers", perceptual aliasing, false loop closures.
Candidate citations, to verify: Heinly et al. ECCV 2014; Cai et al. ICCV 2023 (Doppelgangers); Zach et al. CVPR 2010.

### 5.2 Fraction sweep (garden, SfM only, 5 repeats per size)

`results/fraction_sweep_sift_full_splg17.csv`. A run "folds" if >5% of pairs exceed 5° error.

| Front end | Images | Runs | Folds | Median rel. rot. |
|---|---|---|---|---|
| SIFT | 17, 21, 27, 33, 41, 54 | 5 each (30) | **0 / 30** | 0.04–0.07° |
| SP+LG | 17 | 5 | **3 / 5** | 0.5–61° |

SP+LG at 17 images, per repeat: bad-pair fraction 0, 0.44, 0.52, 0, 0.74.
- The fold is **intermittent**: same settings, nondeterministic execution.
- The SP+LG sweep at 21–54 images was never run (lost with the portal session).
- Repeats are "same seed, nondeterministic", not different seeds.

### 5.3 Two sparse-view failure modes (10%)

| Scene | What happened | Who wins |
|---|---|---|
| Garden | SP+LG registers everything but **wrongly** (fold) | SIFT +5.8 dB |
| Phone-easy | SIFT **can't match** across wide gaps: 8/15 registered | SP+LG +3.9 dB |
| Phone-medium | Both intact; SIFT 14/15 | SIFT +1.3 |
| Phone-hard | Both intact | SIFT +1.0 |

Reading: learned matching *bridges* wide baselines (helps easy), but can also make *confident wrong*
matches on ambiguous structure (hurts garden). Neither front end is strictly more robust.

### 5.4 Anomaly: phone-medium SP+LG 100% < 50%

- Per-view: 100% worse than 50% on 8/22 views by >2 dB (worst view 17: −4.7 dB).
- Render shows a **floater**: a large blurry blob in the lower-right foreground, plus haze top-right.
- Poses fine (alignment 0.09%). → 3DGS training artifact in a single run, not an SfM failure.
- Figure: `report/figures/medium_splg_floater_strip.jpg` (GT | 50% | 100%).

### 5.5 Anomaly → finding: sub-pixel test-pose offset (phone-hard 50%)

- SP+LG renders look almost identical to SIFT's, yet **all 21 test views** are 3.3–8.0 dB worse.
- Phase correlation (global 2D shift between render and ground truth): SP+LG median offset **0.84 px** vs SIFT 0.20 px.
- The high-frequency quilt texture makes PSNR very sensitive to sub-pixel offsets.

Shift-corrected PSNR over all runs (`results/shift_corrected_psnr.csv`; 10 px border crop, per-view global shift removed):

| Scene | Views | Raw (SIFT / SP+LG) | Corrected (SIFT / SP+LG) | Offset px (SIFT / SP+LG) |
|---|---|---|---|---|
| Garden | 50% | 26.50 / 26.20 | 26.69 / **27.23** | 0.08 / 0.36 |
| | 100% | 27.76 / 26.53 | 28.08 / **28.19** | 0.12 / 0.45 |
| Phone-easy | 50% | 29.59 / 28.53 | 29.78 / 29.21 | 0.06 / 0.13 |
| | 100% | 30.64 / 29.94 | 30.72 / 30.25 | 0.04 / 0.08 |
| Phone-medium | 50% | 29.33 / 29.40 | 29.48 / **30.35** | 0.18 / 0.48 |
| | 100% | 30.31 / 27.98 | 30.37 / 29.68 | 0.11 / 0.63 |
| Phone-hard | 50% | 31.10 / 25.55 | 32.70 / 32.58 | 0.20 / 0.84 |
| | 100% | 34.10 / 29.32 | 34.15 / 32.62 | 0.02 / 0.35 |

(Raw here uses the 10 px crop, so it differs slightly from §2.)

- Correction closes most of SP+LG's dense-view deficit; SP+LG **ties or leads in 4 of 8**.
- So much of SIFT's lead is **pose precision feeding the test-pose alignment**, not better splats.
- **Caveat:** a global 2D shift is a crude proxy (no rotation/parallax). Diagnostic only; headline stays raw PSNR.
  The proper method is **test-time pose optimization** (future work).
- 10% rows are excluded: offsets there are large (up to 4.5 px) and a shift can't fix a fold.

### 5.6 Why SIFT can beat a learned method (discussion notes)

- Dense views → matching is easy for both; **precision** matters more than robustness.
  SIFT keypoints are sub-pixel refined (DoG quadratic fit); SuperPoint is predicted on a coarser grid.
- COLMAP's thresholds and BA were tuned on SIFT for years.
- Learned matching wins where expected: wide gaps (phone-easy 10%).
- Literature agrees: Meza et al.; Jin et al. IJCV 2021 (verify).

---

## 6. Findings (one line each)

1. SIFT reproduces the Meza et al. garden baseline (27.59 vs 27.71 dB).
2. With 50–100% of views, SIFT matches or beats SP+LG on every scene (raw PSNR).
3. Much of that dense-view lead is sub-pixel test-pose precision, not splat quality (diagnostic).
4. Quality degrades gently 100→50% (mostly ≤1.5 dB; phone-hard 3–4 dB) and collapses 50→10% (4–14 dB).
5. At 10% the failure mode is scene-dependent: a confident fold (SP+LG, garden) vs under-registration (SIFT, phone-easy).
6. The SP+LG fold is intermittent (3 of 5 repeats at 17 images); SIFT never folded (0 of 30, 17–54 images).

---

## 7. Caveats and limitations

- **One training run per config.** Treat PSNR differences under ~0.5 dB as ties.
- **Unequal keypoint budgets:** SIFT 8192 vs SuperPoint 4096 (standard presets; same pair as Meza et al.).
- **SIFT matching uses pycolmap defaults:** the yaml's `ratio_test` / `cross_check` aren't passed through
  (unused `match` variable in `colmap_sift.py`). The defaults are likely the same values; unconfirmed.
- **Different splat back end from Meza et al.** (3DGS vs Mip-Splatting).
- **Don't compare PSNR across scenes** (different resolution and content).
- **No oracle-pose control:** at 10%, "too few views" and "bad poses" are not separated.
- Unexplained SP+LG gap vs Meza (§4).
- **Reference bias (found 2026-12-14):** every reference is SIFT-based (garden: the dataset's COLMAP model;
  phone: `reference/sift/model`). SP+LG's alignment error at 100% matches the reference's own SIFT-vs-learned
  disagreement almost exactly (easy 0.030 vs 0.029%; medium 0.086 vs 0.087%; hard 0.036 vs 0.045%).
  So alignment error partly measures *agreement with a SIFT reference*, and the test poses favour SIFT the same way
  (relevant to the shift diagnostic, §5.5). Reprojection error does not depend on the reference.

---

## 8. Open questions / to discuss

- [ ] Headline framing: "precision vs robustness" thesis + test-pose sensitivity?
- [ ] Is the shift-corrected diagnostic in the main paper or a short paragraph only?
- [ ] Main figure: PSNR vs fraction (4 panels) — to make in the notebook.
- [ ] Verify Meza numbers and doppelganger / Jin et al. citations against the papers.
- [ ] Which render strips make the cut (page budget).

---

## 9. File index

| File | Contents |
|---|---|
| `results/all_runs.csv` | All 24 runs: SfM stats, alignment errors, PSNR/SSIM/LPIPS, Gaussian count |
| `results/garden.csv` | Garden subset (wave 1) |
| `results/fraction_sweep_sift_full_splg17.csv` | Sweep: 30 SIFT + 5 SP+LG runs |
| `results/fraction_sweep_partial_run1.csv` | First (interrupted) sweep attempt |
| `results/shift_corrected_psnr.csv` | Shift-corrected PSNR diagnostic, 24 runs |
| `results/garden_frac010_cameras.png` | Fold camera plot |
| `outputs/<scene>/<fe>/frac_XXX/eval/metrics.json` | Per-run metrics |
| `outputs/<scene>/<fe>/frac_XXX/splat/renders/` | GT \| render test images |
| `outputs/<scene>/<fe>/frac_XXX/splat/ckpts/` | Trained models (phone scenes only) |
| `outputs/phone_*/reference/agreement.json` | Reference agreement |
| `report/` | CVPR skeleton (tables, figures, TODO notes) |
