#!/usr/bin/env bash
# Laptop <-> portal transfers for what git doesn't carry (data/ and outputs/ are gitignored).
# Usage: scripts/sync_portal.sh push | pull
set -euo pipefail
cd "$(dirname "$0")/.."
REMOTE=gpu-portal:ICS483-Final-Project-Splats          # "gpu-portal" = Host entry in ~/.ssh/config
case "${1:-}" in
  push)   # -R keeps the relative paths, so files land at the same place on the box
    rsync -avPR data/frames/phone_* data/splits/phone_* \
                data/raw/mipnerf360/garden/images data/raw/mipnerf360/garden/sparse "$REMOTE/" ;;
  pull)   # results only: skip checkpoints, feature files, COLMAP databases and PNG caches
    rsync -avP --exclude ckpts --exclude '*.h5' --exclude database.db --exclude '*_png' \
          "$REMOTE/outputs/" outputs/
    rsync -avP "$REMOTE/results/" results/
    rsync -avP "$REMOTE/*.log" . ;;
  *) echo "usage: $0 push|pull"; exit 1 ;;
esac