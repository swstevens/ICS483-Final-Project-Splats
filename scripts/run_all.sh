#!/usr/bin/env bash
# Full sweep: every scene x front end x fraction. Meant for overnight queuing.
set -euo pipefail
SCENES=(${SCENES:-mipnerf360_garden})
FRONTENDS=(sift superpoint_lightglue)
FRACTIONS=(1.0 0.5 0.1)

for scene in "${SCENES[@]}"; do
  uv run splatbench split "$scene"
  for fe in "${FRONTENDS[@]}"; do
    for frac in "${FRACTIONS[@]}"; do
      uv run splatbench sfm "$scene" --frontend "$fe" --fraction "$frac"
      uv run splatbench train "$scene" --frontend "$fe" --fraction "$frac"
      uv run splatbench evaluate "$scene" --frontend "$fe" --fraction "$frac"
    done
  done
done
