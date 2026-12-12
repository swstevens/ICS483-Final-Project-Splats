#!/usr/bin/env bash
# One-time setup of a fresh GPU portal box. Safe to re-run: every step checks first.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.local/bin:$PATH"
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh      # uv's official installer

# 1. conda env with the CUDA 12.4 compiler + gcc 12 (needed to compile fused-ssim)
if [ ! -d ~/miniforge3 ]; then
  curl -L -o ~/miniforge.sh https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
  bash ~/miniforge.sh -b -p ~/miniforge3
fi
source ~/miniforge3/etc/profile.d/conda.sh
conda env list | grep -q '^cuda124 ' || conda create -y -n cuda124 -c conda-forge --override-channels \
  "cuda-version=12.4" cuda-nvcc cuda-cudart-dev libcublas-dev libcusparse-dev libcusolver-dev libcurand-dev "gxx=12"

# 2. project env, built with that toolchain (A100 = compute capability 8.0)
conda activate cuda124
export CUDA_HOME=$CONDA_PREFIX CPATH=$CONDA_PREFIX/targets/x86_64-linux/include \
       LIBRARY_PATH=$CONDA_PREFIX/targets/x86_64-linux/lib TORCH_CUDA_ARCH_LIST=8.0
uv sync --extra learned --extra splat --extra metrics
conda deactivate

# 3. hloc's SuperPoint code: a git submodule that the pip package doesn't include (pinned commit)
T=.venv/lib/python3.10/site-packages/third_party/SuperGluePretrainedNetwork
if [ ! -f "$T/models/superpoint.py" ]; then
  mkdir -p "$T" && (cd "$T" && git init -q && git remote add origin https://github.com/magicleap/SuperGluePretrainedNetwork.git \
    && git fetch -q --depth 1 origin ddcf11f42e7e0732a0c4607648f9448ea8d73590 && git checkout -q FETCH_HEAD)
fi

# 4. smoke tests: GPU + compiled kernels, and hloc's SuperPoint import
uv run python -c "import torch, fused_ssim, gsplat; x=torch.rand(1,3,64,64,device='cuda',requires_grad=True); print(torch.cuda.get_device_name(0), float(fused_ssim.fused_ssim(x, torch.rand_like(x))))"
uv run python -c "from hloc.extractors.superpoint import SuperPoint; print('hloc SuperPoint OK')"
echo "setup done"