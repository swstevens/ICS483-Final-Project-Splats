# AI Use Log

## Tools used

- Claude Code (VS Code extension), model Claude Opus 5.5 (`claude-opus-5-5`)

---

## [2026-12-03 07:20]

**Context:** Setting up the dev container (WSL + Podman) for the project.

**Prompt/request:** Where the project files live on the WSL side, and how to reopen the dev container in the right folder.

**What Claude did:** Explained that the repo is in a "Clone Repository in Container Volume" volume (gave the WSL path under `~/.local/share/containers/storage/volumes/...`) and how to reopen it from Remote Explorer / Open Recent. Warned that unpushed work lives only in the volume.

**How I checked it:** Not yet checked.

**Outcome:** Information only; no files changed.

## [2026-12-03 07:30]

**Context:** Step 1 (splits), `src/splatbench/data/splits.py`.

**Prompt/request:** Copy my existing split code from my whale-boat repo into the project as a starting point.

**What Claude did:** File edit: copied `src/whaleboat/data.py` from github.com/swstevens/ics635-whale-boat-detection verbatim over the `splits.py` stub (no modifications). Listed which parts map to step 1 (`make_split` shape, leakage asserts, `describe_split`) and which are whale-boat specific.

**How I checked it:** `git diff --stat` on the copy.

**Outcome:** Copy kept as the base to strip down.

## [2026-12-03 07:40]

**Context:** Step 0 (gsplat data format).

**Prompt/request:** Set up gsplat as a reference for step 0.

**What Claude did:** Cloned gsplat v1.5.3 into `third_party/gsplat` (added `third_party/` to `.gitignore`). Located the relevant code in `examples/datasets/colmap.py`: filename sort (line 157) and `indices % test_every == 0` test split (lines 365-369). Pointed out that gsplat's split is over *registered* images only, so my own filename lists are needed when SfM front ends drop different frames.

**How I checked it:** Read the lines in the cloned source.

**Outcome:** Clone kept as read-only reference.

## [2026-12-03 07:50]

**Context:** Step 1 design: test frames and ablation subsets.

**Prompt/request:** How the every-8th test rule interacts with the 10% subset.

**What Claude did:** Explained the design. Claude first guessed (wrongly) that "8" referred to a leakage window and proposed gap/block hold-outs; withdrew that after I pasted the earlier explanation. Then explained stride subsets over the training list (1/2/10), which are nested automatically because each stride divides the next. Computed garden counts: 185 frames -> 24 test, 161/81/17 train.

**How I checked it:** Counts computed with a short script; test count matches the 24 test images in a NerfBaselines garden result.

**Outcome:** Chose strides over linspace; dropped the `seed` argument.

## [2026-12-03 08:00]

**Context:** Getting the Mip-NeRF 360 garden data.

**Prompt/request:** Check my garden download, then help download the right one.

**What Claude did:** Identified my download as a NerfBaselines COLMAP-MVS *result* (mesh, test renders, metrics), not the dataset. Used its 24 `gt-color` names (DSC07956, +8 ...) as a cross-check of the split rule. File edit: rewrote `scripts/download_mipnerf360.sh` (new code: scene argument, resumable curl, extract only `garden/*`, delete zip) and started the 12.5 GB download.

**How I checked it:** Not yet checked (download in progress).

**Outcome:** Note: the script rewrite was new code written by Claude, beyond what AGENTS.md allows; to review/decide whether to keep.

## [2026-12-03 08:10]

**Context:** Step 1 (splits), after reading CLAUDE.md / AGENTS.md.

**Prompt/request:** Move on to step 1 (strip the whale-boat copy down and add the new split logic).

**What Claude did:** Showed code in chat (not written to files): a full replacement `splits.py` with `make_split` (every-8th test, stride 1/2/10 nested train subsets, leakage + nesting asserts), `describe_split`, `write_split`, with citation comments. Suggested expected-count asserts for garden and flagged that `.gitignore`'s `!data/splits/*.txt` misses per-scene subfolders.

**How I checked it:** Download finished (185 garden images, `sparse/0` present). Claude ran a shell check: every-8th frame names by sorted filename match the 24 NerfBaselines garden test views exactly. The Python code itself is not yet run (no Python in container).

**Outcome:** Not yet written into my files.

## [2026-12-05 —]

**Context:** Planning the next step after the garden download.

**Prompt/request:** Where we left off, and whether training is next.

**What Claude did:** Explained status and build order: `splits.py` is still the unmodified whale-boat copy (step 1 not yet written), step 2 (SIFT) comes before step 3 (training) in the build order, and the dev container has no Python and no GPU passthrough (`/dev/dxg` missing), which blocks both SfM and training. Explained what a GPU-enabled container needs. No code shown, no files changed.

**How I checked it:** Claude inspected `git status`, `splits.py`, `pyproject.toml`, and the container's devices.

**Outcome:** Pending my decision on order.

## [2026-12-05 —]

**Context:** Environment setup: Python packages in the dev container.

**Prompt/request:** Start by adding the Python packages to the dev container.

**What Claude did:** Suggested config (shown in chat, not written to files): `devcontainer.json` additions to install uv with Astral's official installer in `postCreateCommand` and run `uv sync` (uv provides Python 3.11 from `.python-version`), plus VS Code settings that point at `.venv`. Explained installing the extras (`splat`, `metrics`, `learned`) separately, and two heads-ups: gsplat from PyPI compiles CUDA kernels on first use (needs the GPU step / CUDA toolkit or gsplat's prebuilt wheels), and the pycolmap PyPI wheel runs SIFT on CPU.

**How I checked it:** Not yet checked.

**Outcome:** Pending.

## [2026-12-05 —]

**Context:** Environment setup: GPU access in the dev container (WSL2 + rootless Podman).

**Prompt/request:** How to set up the GPU.

**What Claude did:** Explained the GPU path (Windows NVIDIA driver -> WSL -> Podman via CDI -> container) and gave steps: check `nvidia-smi` in WSL, install the NVIDIA Container Toolkit from NVIDIA's official apt repo, generate a CDI spec with `nvidia-ctk cdi generate`, test with `podman run --device nvidia.com/gpu=all`, then add `runArgs` to `devcontainer.json` (shown in chat, not written). Flagged that the CUDA compiler for gsplat is a separate decision, and that the Ubuntu 26.04 (`resolute`) base image may not be supported by NVIDIA's CUDA apt repo.

**How I checked it:** Not yet checked. Claude confirmed `devcontainer.json` already has the uv changes, but the container hasn't been rebuilt (no uv or `.venv` yet).

**Outcome:** Pending.

## [2026-12-05 —]

**Context:** Environment setup: GPU, debugging how to reach the WSL side.

**Prompt/request:** `wsl` failed with a missing Ubuntu `ext4.vhdx`; I use Podman Desktop so I don't have to set up a distro.

**What Claude did:** Explained that Podman Desktop runs its own WSL distro (`podman-machine-default`, Fedora-based), which is where the containers and the volume live; the broken default Ubuntu entry can be ignored. Corrected its earlier instructions: run the steps in the Podman machine (`podman machine ssh`), install the NVIDIA Container Toolkit with `dnf` (the Fedora/RPM repo) instead of apt, and test with `--security-opt=label=disable` (following Podman Desktop's GPU guide).

**How I checked it:** Not yet checked.

**Outcome:** Pending.

## [2026-12-05 —]

**Context:** Environment setup: GPU passthrough verified on the Podman side.

**Prompt/request:** The `podman run --device nvidia.com/gpu=all` test printed my RTX 3070; what next.

**What Claude did:** Gave the next steps: add `runArgs` to `devcontainer.json` (shown in chat), rebuild, and checks to run inside the container (`nvidia-smi`, Python version, pycolmap import, then torch CUDA after `uv sync --extra splat --extra metrics`).

**How I checked it:** I ran the Podman test myself: `GPU 0: NVIDIA GeForce RTX 3070`.

**Outcome:** Pending rebuild.
