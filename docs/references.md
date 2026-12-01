# References

Compiled from the proposal (`docs/proposal.pdf`). BibTeX for all entries is in `references.bib`.

## From the proposal

| # | Paper | Role in project | Links |
|---|-------|-----------------|-------|
| 1 | Meza, Oswald, Sattler. **Benchmarking Efficient & Effective Camera Pose Estimation Strategies for Novel View Synthesis.** arXiv:2603.20428, 2026. | **Main prior work / comparison target.** Benchmarks SIFT, SuperPoint, LightGlue, COLMAP, GLOMAP and feed-forward models (VGGT, MASt3R-SfM) for 3DGS on *curated* datasets. | [arXiv](https://arxiv.org/abs/2603.20428) |
| 2 | Kerbl, Kopanas, Leimkühler, Drettakis. **3D Gaussian Splatting for Real-Time Radiance Field Rendering.** ACM TOG 42(4), 2023. | Reconstruction method for all experiments. | [arXiv](https://arxiv.org/abs/2308.04079) · [project](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/) |
| 3 | Schönberger, Frahm. **Structure-from-Motion Revisited.** CVPR 2016. | COLMAP incremental SfM; classical front end + shared mapper. | [paper](https://openaccess.thecvf.com/content_cvpr_2016/html/Schonberger_Structure-From-Motion_Revisited_CVPR_2016_paper.html) · [COLMAP](https://colmap.github.io/) |
| 4 | Lindenberger, Sarlin, Pollefeys. **LightGlue: Local Feature Matching at Light Speed.** ICCV 2023. | Learned matcher (with SuperPoint). | [arXiv](https://arxiv.org/abs/2306.13643) · [code](https://github.com/cvg/LightGlue) |

### What to pull from each

- **[1] Meza et al.** — their exact splat settings, LPIPS backbone, test-split convention and how they pose test views. Match these or your numbers won't be comparable.
- **[2] Kerbl et al.** — default training hyperparameters (30k iters, densification schedule) and the Mip-NeRF 360 evaluation protocol (every 8th image held out).
- **[3] Schönberger & Frahm** — incremental mapping, next-best-view selection, BA; useful for explaining *why* registration fails on sparse casual captures.
- **[4] Lindenberger et al.** — adaptive depth/width (early exit), comparison against SuperGlue; matching-quality metrics.

## Missing from the proposal (recommended additions)

The proposal uses these but does not cite them.

| Paper | Why | Links |
|-------|-----|-------|
| DeTone, Malisiewicz, Rabinovich. **SuperPoint: Self-Supervised Interest Point Detection and Description.** CVPRW 2018. | Half of the learned front end. | [arXiv](https://arxiv.org/abs/1712.07629) |
| Lowe. **Distinctive Image Features from Scale-Invariant Keypoints.** IJCV 60(2), 2004. | SIFT + ratio test. | [paper](https://www.cs.ubc.ca/~lowe/papers/ijcv04.pdf) |
| Fischler, Bolles. **Random Sample Consensus.** CACM 24(6), 1981. | RANSAC (geometric verification). | [doi](https://doi.org/10.1145/358669.358692) |
| Barron et al. **Mip-NeRF 360: Unbounded Anti-Aliased Neural Radiance Fields.** CVPR 2022. | Control/benchmark scene. | [arXiv](https://arxiv.org/abs/2111.12077) · [data](https://jonbarron.info/mipnerf360/) |
| Sarlin, Cadena, Siegwart, Dymczyk. **From Coarse to Fine: Robust Hierarchical Localization at Large Scale.** CVPR 2019. | hloc toolbox (runs SuperPoint+LightGlue → COLMAP). | [arXiv](https://arxiv.org/abs/1812.03506) · [code](https://github.com/cvg/Hierarchical-Localization) |
| Ye et al. **gsplat: An Open-Source Library for Gaussian Splatting.** 2024. | Splat training library. | [arXiv](https://arxiv.org/abs/2409.06765) · [code](https://github.com/nerfstudio-project/gsplat) |
| Tancik et al. **Nerfstudio: A Modular Framework for Neural Radiance Field Development.** SIGGRAPH 2023. | splatfacto comparison trainer. | [arXiv](https://arxiv.org/abs/2302.04264) · [code](https://github.com/nerfstudio-project/nerfstudio) |
| Wang, Bovik, Sheikh, Simoncelli. **Image Quality Assessment: From Error Visibility to Structural Similarity.** IEEE TIP 13(4), 2004. | SSIM. | [doi](https://doi.org/10.1109/TIP.2003.819861) |
| Zhang, Isola, Efros, Shechtman, Wang. **The Unreasonable Effectiveness of Deep Features as a Perceptual Metric.** CVPR 2018. | LPIPS. | [arXiv](https://arxiv.org/abs/1801.03924) |

## Tools

| Tool | Use | Docs |
|------|-----|------|
| COLMAP / pycolmap | SIFT extraction, matching, mapping | https://colmap.github.io/pycolmap/ |
| hloc | SuperPoint + LightGlue → COLMAP | https://github.com/cvg/Hierarchical-Localization |
| gsplat | 3DGS training (primary) | https://docs.gsplat.studio/ |
| nerfstudio (splatfacto) | 3DGS training (comparator) | https://docs.nerf.studio/nerfology/methods/splat.html |
| CVPR author kit | Report template | https://github.com/cvpr-org/author-kit |
