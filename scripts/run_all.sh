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
      tag=$(printf "%03d" "$(python3 -c "print(round($frac*100))")")
      [ -f "outputs/$scene/$fe/frac_$tag/eval/metrics.json" ] && continue    # resume: skip finished runs
      uv run splatbench sfm "$scene" --frontend "$fe" --fraction "$frac"
      uv run splatbench train "$scene" --frontend "$fe" --fraction "$frac"
      uv run splatbench evaluate "$scene" --frontend "$fe" --fraction "$frac"
      rm -rf "outputs/$scene/$fe/frac_$tag/splat/ckpts"                      # free ~1.5 GB per run
    done
  done
done
