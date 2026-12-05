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

## [2026-12-05 —]

**Context:** Environment setup: checking the rebuilt dev container.

**Prompt/request:** Run the basic checks to make sure the container works.

**What Claude did:** Ran checks in the container: `nvidia-smi` shows the RTX 3070, `.venv` Python 3.11.18, pycolmap 4.2.1 imports, `pytest` gives 2 passed. Found that `import cv2` fails (`libxcb.so.1` missing, because `opencv-python` is the GUI build) and suggested switching to `opencv-python-headless` or apt-installing the X11 libraries. Started `uv sync --extra splat --extra metrics` to install torch and gsplat. Explained that the CUDA torch install is about 5–7 GB (torch wheel plus NVIDIA libraries), and doubled in `.venv` because of `UV_LINK_MODE=copy`.

**How I checked it:** Claude ran the commands; output is shown in the session.

**Outcome:** Pending: cv2 fix choice, then torch CUDA and gsplat checks.

## [2026-12-05 —]

**Context:** Environment setup: torch and gsplat checks after installing the `splat` and `metrics` extras.

**Prompt/request:** (Continuation) Finish the basic checks.

**What Claude did:** Checked that torch 2.6.0+cu124 sees the RTX 3070 and runs a CUDA matmul. Ran a minimal `gsplat.rasterization` render (scratch script outside the repo, written against the gsplat 1.5.x API). It failed: gsplat from PyPI compiles its CUDA kernels on first use, and the container has no `setuptools` and no `nvcc`. Checked gsplat's official prebuilt-wheel index (docs.gsplat.studio/whl, from gsplat's docs/INSTALL_WIN.md). For 1.5.3 the Linux wheels exist only for Python 3.10 with torch ≤ 2.4 (e.g. `pt24cu124`), and there are none for Python 3.11 or torch 2.6. Laid out two options: drop to Python 3.10 + torch 2.4 and use the prebuilt wheel, or add the CUDA 12.4 toolkit to the container and let gsplat compile.

**How I checked it:** Claude ran the commands; error trace and wheel listing shown in the session.

**Outcome:** Pending my decision.

## [2026-12-05 —]

**Context:** Environment setup: fixing the OpenCV `libxcb.so.1` import error.

**Prompt/request:** `apt-get install libxcb1 libgl1 libglib2.0-0` failed with "Unable to locate package".

**What Claude did:** Explained the cause: the dev container base image ships with empty apt package lists, so `apt-get update` has to run before `apt-get install`. Gave the fixed command, and a `postCreateCommand` addition (shown in chat) so the fix survives a rebuild.

**How I checked it:** Claude checked that `/var/lib/apt/lists` in the container is empty.

**Outcome:** Pending.

## [2026-12-05 —]

**Context:** Environment setup: switching to dependencies that need no compiling.

**Prompt/request:** Switch to headless OpenCV; I don't want to spend time building packages just to work on this machine.

**What Claude did:** Edited config files (with my approval):
- `pyproject.toml`: `opencv-python` → `opencv-python-headless`.
- `requires-python` → `>=3.10,<3.11` and `.python-version` → 3.10.
- `splat` extra pinned to `torch>=2.4,<2.5` and `gsplat==1.5.3`.
- Added a uv `constraint-dependencies` entry that keeps torch on 2.4.
- Added gsplat's official prebuilt-wheel index (`https://docs.gsplat.studio/whl/pt24cu124`, cited in a comment from gsplat's docs/INSTALL_WIN.md) as an explicit uv source for gsplat.

Reason: gsplat 1.5.3 prebuilt Linux wheels exist only for cp310 + torch ≤ 2.4. Re-ran `uv lock` and `uv sync --extra splat --extra metrics`.

**How I checked it:** Claude reviewed `git diff`. The lock/sync result and the test render are recorded in the next entry.

**Outcome:** Applied. Config edits, not project code.

## [2026-12-05 —]

**Context:** Environment setup: checks after rebuilding on Python 3.10 + torch 2.4.

**Prompt/request:** (Continuation) Re-run the checks after the rebuild.

**What Claude did:** Ran the checks:
- Python 3.10.22, cv2 4.10.0 (headless) imports, pycolmap 4.2.1.
- torch 2.4.1+cu124 sees the RTX 3070; gsplat 1.5.3+pt24cu124.
- `pytest`: 2 passed.

The gsplat render first failed again on `import setuptools`. Claude traced it: `gsplat/cuda/_backend.py` imports `torch.utils.cpp_extension` at the top of the module, which imports setuptools, even though it then loads the prebuilt `csrc.so` (line 166). Claude added `setuptools` to the `splat` extra in `pyproject.toml`, with a comment explaining why. After that, the test render ran with no compiling: output shape (1, 128, 128, 3), mean alpha 0.084 (nonzero, so the Gaussians are visible).

**How I checked it:** Claude ran the commands; output is shown in the session.

**Outcome:** Environment working for SfM (pycolmap), OpenCV, torch CUDA, and gsplat rendering.

## [2026-12-05 —]

**Context:** Step 3 (splat training): planning how to port gsplat's `simple_trainer.py`.

**Prompt/request:** Start porting the training functions.

**What Claude did:**
- Read gsplat v1.5.3 `examples/` (vendored in `third_party/gsplat`). Found two blockers to running it as-is: `datasets/colmap.py` uses `SceneManager` from the rmbrualla pycolmap fork (same import name as official pycolmap), and `simple_trainer.py` imports `fused_ssim` (a CUDA package that must be compiled from git; not on PyPI).
- Checked gsplat `main` (v1.6.0, unreleased; needs torch 2.9, so it can't be used directly). Its `colmap.py` already uses the official `pycolmap.Reconstruction` (commit d5e65e1).
- Proposed a 5-step plan: (A) copy examples into `src/splatbench/splat/gsplat_examples/` and add the pure-Python deps; (B) port Parser to official pycolmap; (C) filename-list split in `Dataset`; (D) replace fused_ssim with the 3DGS PyTorch SSIM; (E) `train_gsplat()` builds the CLI command from `splat.yaml`. Every edit marked `# SPLATBENCH:` so a diff against third_party shows the changes.
- Showed code in chat (not written to files) for A (`cp` command + dependency list from gsplat's requirements.txt) and B (Parser loading + points block, cited to gsplat main d5e65e1).
- Suggested sanity checks: 185 images and 138766 points, K/4 values, and a point-projection check of the pose convention.

**How I checked it:** Claude verified the pycolmap 4.2.1 API on garden `sparse/0`: `cam_from_world()` is a method returning 3x4; PINHOLE params; `calibration_matrix()`; 185 registered images; 138766 points; track elements. I haven't run the ported code yet.

**Outcome:** Pending: I write A and B.

## [2026-12-05 —]

**Context:** Step 3, part B: checking my Parser port to the official pycolmap.

**Prompt/request:** What "run the checks" meant.

**What Claude did:** Explained that it meant executing a small Python test against my edited Parser. Claude then wrote and ran a scratch check script outside the repo (`check_parser.py` in its scratchpad) on garden at factor 4. Results:
- 185 images, (138766, 3) points (both asserts pass), 1 camera.
- K fx ≈ 962, image size (1297, 840).
- Pose-convention check: 87% of points are in front of camera 0, and 62% of those project inside the image.

Also noted that the first Parser load wrote the one-time downscaled cache `images_4_png/` (≈1.5 min).

**How I checked it:** Ran it; output shown in the session.

**Outcome:** My Parser port (steps A and B) works. Next: step C (filename split).

## [2026-12-05 —]

**Context:** Step 3: reviewing the copied gsplat examples, ruff errors, and starting step C (filename split).

**Prompt/request:** Give me more challenge: explain why the code works before I implement. Go over the imported example files, explain the ruff errors, then move on to dataset creation.

**What Claude did:**
- Explained which of the 14 copied example files `simple_trainer.py` actually uses and what each does.
- Ran ruff: 107 errors in the copied code, all style (UP045, I001, F401…). Recommended excluding the folder with ruff's `extend-exclude` rather than fixing them, so the diff against upstream stays clean. Pointed me to the docs instead of writing the line.
- Noted the 3 B905 errors in the old whale-boat `splits.py`.
- For step C, explained how `Parser` sorting and `Dataset` modulo indexing work and why a name-based split is needed (modulo over registered images shifts when SfM drops frames). Gave design questions: unregistered names, overlap, ordering, test-view points in initialisation. Gave a signature skeleton (no body) and the checks it must pass.

**How I checked it:** Claude ran `ruff check` for the error counts; file roles come from reading simple_trainer.py's imports.

**Outcome:** I'm writing step C myself. Claude saved a memory that I prefer explanation-first with less ready-made code.

## [2026-12-05 —]

**Context:** Step 3, part C: name-based train/test split in gsplat's `Dataset`, and why `ruff` isn't found in my terminal.

**Prompt/request:** Why does my terminal say ruff can't be found; then move on to the dataset loading changes.

**What Claude did:**
- Ruff: explained that ruff is installed in `.venv` (dev group) but my terminal hadn't activated the venv. Fixes: `uv run ruff`, `source .venv/bin/activate`, or a new VS Code terminal. Editor marks come from the ruff extension's own copy of ruff.
- Step C: in line with my explain-first request, gave a decision table with reasoning (skip and record unregistered names; assert on overlap/duplicates; keep indices sorted for eval render numbering) and building blocks (name→index dict, integer dtype for an empty array, keep the upstream `None` branch, tyro turns Config fields into CLI flags). Pointed to exact lines in `Dataset.__init__`, `Config`, `Runner.__init__`. Gave a check snippet: the name-based split must equal the modulo split on garden, and a bogus name must be skipped and recorded. No implementation code given.

**How I checked it:** Claude confirmed in my copy that `Dataset` is unchanged (lines 351–357) and that ruff is at `.venv/bin/ruff`.

**Outcome:** I'm writing part C myself.

## [2026-12-05 —]

**Context:** Step 3, part C: `Dataset.__init__` name-based split.

**Prompt/request:** I didn't understand the explanation of the `__init__` changes.

**What Claude did:** Re-explained with a 6-image toy example:
- The current code stores positions (`indices`), not names, using the modulo rule.
- The new version should map names from the split file to positions.
- Why: if SfM drops an image, positions shift and the modulo rule silently changes the test set; lookup by name doesn't.
- Unregistered names are skipped and recorded.

Gave a 4-step plain-English outline and the hint of a name→position dict built with `enumerate`. No code beyond quoting the existing lines.

**How I checked it:** Worked the toy example by hand (modulo gives a, e after dropping b; name lookup keeps a, d).

**Outcome:** I'm writing it myself.

## [2026-12-05 —]

**Context:** Step 3, part C: review of my first draft of the name-based `Dataset.__init__`.

**Prompt/request:** "So something like that?" (asked Claude to check my draft).

**What Claude did:** Reviewed my draft (no code written to files). The overall structure was right. Issues found:
1. The map should be built from `parser.image_names` before the loop as name→position (my draft had `self.image_map[] = name`, a syntax error, and never captured positions).
2. `self.image_names` is never assigned (AttributeError), and the parameter name had a typo (`iamges_names`).
3. Type hint should be `Optional[List[str]]`, not `dict[list]`.
4. Dicts have no `.sort()` and `list.sort()` returns None; use `sorted` + `np.array` with an int dtype.
5. `missing` should be a list.
6. Use `is not None` instead of truthiness.
7. Add a duplicate-name assert (train/test overlap belongs in Runner).

Plus: add a `# SPLATBENCH:` comment.

**How I checked it:** Claude read my diff against upstream; not run yet.

**Outcome:** I'm revising it.

## [2026-12-05 —]

**Context:** Step 3, part C: second review of my `Dataset.__init__`, plus explanations of `enumerate` and of Parser vs Dataset names.

**Prompt/request:** How `enumerate` works; why `image_names` and `parser.image_names` are separate; review my revised code.

**What Claude did:**
- Explained `enumerate` and dict comprehensions with a generic list example.
- Explained that one Parser (all registered images from one SfM run, which must share a coordinate system) is shared by the train and val Datasets, each of which selects its subset by name.
- Ran my revised code against the modulo rule on garden: indices `[0 1 2 3 4 5]` (object dtype) vs expected `[0 8 16 …]`, so not equal. My val frame 1 was DSC07957 instead of DSC07964.
- Diagnosed the cause: I enumerated the requested list (position in the test list) instead of building a name→position map from `parser.image_names`, which silently selects the first 24 images.
- Also flagged `dtype=dict`→int, the type hint, and the missing duplicate assert.

**How I checked it:** Claude ran my code. Output shown in the session.

**Outcome:** I'm fixing it.

## [2026-12-05 —]

**Context:** Step 3, part C finished; starting part C2 (wiring into simple_trainer).

**Prompt/request:** Several clarifying questions (`enumerate`, why `sorted` + `np.array`), a request for clearer instructions, then "what's next".

**What Claude did:**
- Traced my loop vs the correct one in a table using the toy example.
- Explained why the album (`parser.image_names`) is what gets enumerated.
- Explained `sorted` (order, returns a list) vs `np.array(dtype=np.int64)` (type consistency with the modulo branch; the empty case). Searched for uses of `.indices` (only `__len__`/`__getitem__`).
- Gave exact line-by-line edit instructions for my draft.
- Verified my final version on garden: val indices equal the modulo rule (24, int64) and train equal (161). Found that `missing` was a local variable, so the record is lost (AttributeError); told me to use `self.missing` and add a log line.
- Gave instructions (no code) for wiring: two `Optional[str]` Config fields (tyro makes them CLI flags), a file-reading helper that strips blank lines, a train/test overlap assert in `Runner.__init__`, and passing `image_names` to both Datasets. Testing waits on step D (fused_ssim import).

**How I checked it:** Claude ran my Dataset against the modulo rule. Output shown in the session.

**Outcome:** Dataset part working, pending the `self.missing` fix. I'm writing the wiring next.

## [2026-12-05 —]

**Context:** Step 3, parts C2 (Runner wiring) and D (SSIM): how to run the trainer.

**Prompt/request:** Questions about the file path for `train_list`/`test_list`, a request for more detail on reading the list files, and how to run it.

**What Claude did:**
- Explained the path fields: `str`, default None, passed as CLI flags, files planned at `data/splits/<scene>/*.txt`.
- Explained the reader helper in detail: handle None, `open`, `strip()`, skip blank lines, an overlap assert only when both lists are given.
- Reviewed my wiring. The overlap assert and the `image_names=` arguments are good, but my `read_name_list` reads a directory listing, while the split format is a one-name-per-line text file. Recommended text files (small, versioned, no image copies). Reminded me that `self.missing` is still local.
- Explained how to run: the trainer can't import until fused_ssim is replaced. Gave a 200-step smoke-test command, explaining each flag.
- Generated stand-in split files (every 8th sorted garden frame; 24 test, 161 train) in Claude's scratchpad, outside the repo.
- For step D, explained what fused_ssim computes (11×11 Gaussian, σ=1.5, valid padding) and suggested `torchmetrics.functional.structural_similarity_index_measure` (already a dependency, same defaults, differentiable) as the replacement. Described the edits; I write them.

**How I checked it:** Claude read my simple_trainer.py edits and confirmed the stand-in files have 24/161 lines. The torchmetrics equivalence is from its documented defaults and isn't checked numerically yet.

**Outcome:** I'm fixing `read_name_list` and `self.missing`, then doing step D.

## [2026-12-05 —]

**Context:** Step 3, part C2: split file format.

**Prompt/request:** Why is the split a text file? Then: I'll change my `read_name_list` (which read a directory) to the text-file format.

**What Claude did:** Explained the reasons for text files: images must stay in one folder for SfM/Parser, nested subsets would duplicate images, text is versionable, pycolmap/Dataset already take name lists, easy to check. Claude first misread my reply as keeping the directory version and briefly switched the scratch stand-ins to symlink folders, then corrected this and restored the stand-in text files (24 test / 161 train).

**How I checked it:** Claude confirmed the stand-in file line counts.

**Outcome:** Keeping text files as planned; I'm rewriting `read_name_list` myself. Next: `self.missing` fix and step D.

## [2026-12-05 —]

**Context:** Environment: making the dev container able to compile CUDA extensions.

**Prompt/request:** Stop swapping out compiled packages. Set the container up so compiled code (fused-ssim) builds, because training without it would be too slow.

**What Claude did:** Acknowledged it had misread my earlier "don't want to build packages" as "avoid compiled code". Found the current base image (Ubuntu 26.04) has gcc 15, which CUDA 12.4's nvcc doesn't support. Edited config (with my go-ahead):
- `devcontainer.json`: base image → `docker.io/nvidia/cuda:12.4.1-devel-ubuntu22.04` (nvcc 12.4 matching torch cu124, gcc 11); `common-utils` feature for the `vscode` user; `TORCH_CUDA_ARCH_LIST=7.5;8.6`; postCreate installs ffmpeg and git, uv, and runs `uv sync --extra splat --extra metrics`.
- `pyproject.toml`: added `fused-ssim` from git at the commit pinned in gsplat v1.5.3's `examples/requirements.txt`; uv `extra-build-dependencies` (build against the env's torch, `match-runtime`); `dependency-metadata` so `uv lock` works without CUDA.

The SSIM swap to torchmetrics is dropped; simple_trainer keeps `fused_ssim` unchanged.

**How I checked it:** `uv lock` resolves (275 packages, fused-ssim added). Read fused-ssim's setup.py (imports torch, auto-detects GPU arch). Confirmed the image tag exists on Docker Hub. The compile itself can only be tested after I rebuild the container.

**Outcome:** Pending container rebuild.
