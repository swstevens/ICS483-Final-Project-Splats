# Remaining schedule (Dec 10 – Dec 17, 2026)

Final report: **Wed Dec 16** (2 late days allowed → Dec 18). Presentation: **Thu Dec 17**, in person, 35%, no late days. Budget: ~3–4 h hands-on per evening, shared with another
report. Compute runs unattended overnight. **Rule: finish the code before the big sweep.**

## Scope (full proposal, minus splatfacto)

- Scenes: Mip-NeRF 360 garden (control) + **3 phone captures**
- Front ends: SIFT (pycolmap) vs SuperPoint+LightGlue (hloc)
- Ablation: 100 / 50 / 10% training views, fixed test views
- Training: gsplat, **30k steps**, settings from `configs/splat.yaml`, same on every machine
- Optional: nerfstudio splatfacto comparator (needs separate env, only if time allows)
- Fallback (proposal): if alignment / test poses stall, report SfM-only metrics

Sweep size: 4 scenes × 2 front ends × 3 fractions = **24 SfM + 24 splat runs**.

## Where things run

| Job | Machine | Why |
|---|---|---|
| Development, 10% quick tests | Local (RTX 2060, 6 GB) | Free; 6 GB too small for 30k runs |
| SIFT SfM | Local / any CPU machine, overnight | pycolmap pip build is CPU-only; don't spend A100 hours on it |
| hloc SfM | Local 2060 | Light GPU job |
| Env setup + dry run | **g3.medium** (A100 10 GB slice) | Cheapest per hour; measures real time/1k steps and peak memory |
| 30k splat sweep | **g3.xl** (full A100 40 GB, 32 vCPU) | Fastest; 2–3 runs in parallel |

Compute budget appears to be shared (72.9 h medium = 36.4 h large = 18.2 h xl). Verify.
Pull back only `stats/*.json`, `renders/`, and SfM outputs; leave checkpoints and `.ply`
files on the server except a few for figures/demo.

## Day by day

| | Hands-on (local) | Overnight / unattended |
|---|---|---|
| **Thu Dec 10** ✅ | Env, garden download, SIFT + learned front ends, test poses, gsplat wrapper, CLI (sfm/train/evaluate); garden 10% end to end; learned 50% check. | — |
| **Fri Dec 11** | `reference` command + scene yaml keys; `frames.py`/`extract`; resume-safe `run_all.sh`; commit/push. **A100 setup** (uv sync all extras, fused-ssim arch 8.0, SuperGlue submodule, smoke test). | **Wave 1: garden on A100** (2 front ends × 3 fractions) |
| **Fri/Sat daylight** | **Capture 3 phone scenes**; locally `extract` → `split` → `reference` (check `agreement.json`). | — |
| **Sat Dec 12** | Check garden results; analysis notebook; **start report** (intro, related work, method, garden results). Copy phone frames/references to A100. | **Wave 2: phone scenes on A100** (18 runs) |
| **Sun Dec 13** | Report: experiments with garden + first phone results; other report. | Reruns of failures |
| **Mon Dec 14** | Pull results; tables, figures; results + discussion. | Reruns of failures |
| **Tue Dec 15** | Finish report; start slides. | — |
| **Wed Dec 16** | Submit report (late days available); slides. | — |
| **Thu Dec 17** | Practice, **present**. | — |

**Other report:** due around **Wed Dec 16** (loose), same as this one, so Tue/Wed are
shared and can't absorb both reports. Work on it while the waves run (Sat/Sun nights don't need
you) and on any evening where a step finishes early, so it is mostly drafted by Mon. If this
project slips, the levers are: one fewer phone scene, or the SfM-only fallback, not cutting into
the other report.

## Wave 2 backlog

- **SP+LG settings gap vs Meza et al.** (garden 100%: 26.39 vs their 27.58 dB; SIFT reproduces at 27.59 vs 27.62).
  1. Read their SuperPoint/LightGlue/mapper settings (github.com/jhacsonmeza/sfm-benchmark-nvs) vs hloc's `superpoint_max` / `superpoint+lightglue`; also check hloc's geometric-verification defaults vs pycolmap's.
  2. Add `configs/frontends/superpoint_lightglue_meza.yaml` + registry alias `"superpoint_lightglue_meza": HlocSuperPointLightGlue`; make `hloc_learned.py` apply yaml overrides (deepcopy preset, then `max_keypoints`, `resize_max`, ...).
  3. Local SfM-only check at 50% (~12 min): does reprojection error drop toward SIFT's ~1.1–1.2 px and point count rise?
  4. If yes: add `superpoint_lightglue_meza` to wave 2 for garden (3 runs, ~1.5–2 A100 h). If no: report the gap as a limitation (keypoint localization hypothesis).
- **Extra-fraction SfM-only sweep** (15/20/30% × ~5 repeats, both front ends) to locate the 10% fold; runs locally, no training.

## Risks

- **Alignment + test poses (Fri) is the riskiest step.** Not working by Fri night → fallback.
- **Wave 1 is the pipeline check.** A bug found Sunday still leaves Sun/Mon nights for reruns.
- **CPU SIFT may be slow at full res.** If 100% doesn't finish overnight, lower `max_image_size`
  (e.g. 1600) for both front ends.
- **Casual captures may fail to register.** That is a result, not a bug; check before rerunning.
- **Server sessions may be cut off:** checkpoint and make `run_all.sh` resume-safe.
- Runtime numbers are guesses until the g3.medium dry run.

## Checks per SfM run

- Images registered / total
- Mean reprojection error (reference garden model: 1.20 px)
- 3D point count
