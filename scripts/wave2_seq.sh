#!/usr/bin/env bash
# Wave 2, one phone scene at a time: run wave2.sh for a scene, then delete that scene's
# SfM intermediates (.h5, database.db) before starting the next, to stay within the disk.
# Usage: nohup ./scripts/wave2_seq.sh > wave2_seq.log 2>&1 &
set -euo pipefail
cd "$(dirname "$0")/.."
SCENES=(${SCENES:-phone_easy phone_medium phone_hard})
MIN_FREE_GB=${MIN_FREE_GB:-5}          # one scene needs roughly 3–4 GB at its peak

free_gb() { df -BG --output=avail . | tail -1 | tr -dc '0-9'; }
stamp()   { echo "== $* $(date '+%a %H:%M') | $(free_gb) GB free"; }

for s in "${SCENES[@]}"; do
  stamp "start $s"
  if [ "$(free_gb)" -lt "$MIN_FREE_GB" ]; then
    echo "less than ${MIN_FREE_GB} GB free, stopping before $s"; exit 1
  fi

  # RUN_SWEEP=0 so the garden sweep isn't repeated once per scene
  if ! RUN_SWEEP=0 SCENES="$s" ./scripts/wave2.sh > "wave2_$s.log" 2>&1; then
    echo "wave2.sh failed on $s, see wave2_$s.log"; exit 1
  fi

  n=$(find "outputs/$s" -path '*/eval/metrics.json' | wc -l)
  echo "$s: $n/6 runs have metrics.json"
  if [ "$n" -ne 6 ]; then
    echo "expected 6, keeping intermediates and stopping"; exit 1
  fi

  # Only feature/match files and COLMAP databases: the sparse models (including
  # reference/sift/model, which the runs align test poses to) are kept.
  # sync_portal.sh pull already skips these files, so nothing you'd pull is lost.
  find "outputs/$s" \( -name '*.h5' -o -name 'database.db' \) -delete
  stamp "done $s"
done
stamp "all scenes done"