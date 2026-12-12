#!/usr/bin/env bash
# Wave 2 on the portal: GPU check → inputs check → references → training runs → (optional) sweep.
# Re-runnable: references with an agreement.json and runs with a metrics.json are skipped.
# Usage: nohup ./scripts/wave2.sh > wave2.log 2>&1 &      (RUN_SWEEP=1 to add the SP+LG sweep)
set -euo pipefail
cd "$(dirname "$0")/.."
SCENES=(${SCENES:-phone_easy phone_medium phone_hard})
stamp() { echo "== $* $(date '+%a %H:%M')"; }

# 0. refuse to start without a working GPU (hloc would silently fall back to CPU)
uv run python -c "import torch; assert torch.cuda.is_available(), 'CUDA unavailable'; print('GPU:', torch.cuda.get_device_name(0))"

# 1. inputs present? (data/ is gitignored, so these must have been pushed with rsync)
for s in "${SCENES[@]}"; do
  n=$(find "data/frames/$s" -name '*.jpg' 2>/dev/null | wc -l)
  [ "$n" -gt 0 ] && [ -f "data/splits/$s/test.txt" ] || { echo "missing frames or splits for $s"; exit 1; }
  echo "$s: $n frames"
done

# 2. pose references (both front ends on all frames)
for s in "${SCENES[@]}"; do
  if [ ! -f "outputs/$s/reference/agreement.json" ]; then
    stamp "reference $s"
    uv run splatbench reference "$s"
  fi
  echo "$s agreement: $(tr -d ' \n' < "outputs/$s/reference/agreement.json")"
done

# 3. the 18 training runs (run_all.sh skips finished ones and deletes checkpoints)
stamp "run_all ${SCENES[*]}"
SCENES="${SCENES[*]}" ./scripts/run_all.sh

# 4. optional: rest of the SP+LG fraction sweep on garden (SfM only)
if [ "${RUN_SWEEP:-0}" = 1 ]; then
  stamp "sweep"
  uv run python scripts/sweep_fractions.py
fi
stamp "done"