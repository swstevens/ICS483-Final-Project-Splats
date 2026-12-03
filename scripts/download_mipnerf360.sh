#!/usr/bin/env bash
# Downloads Mip-NeRF 360 (360_v2.zip, ~12.5 GB, all 9 scenes) and extracts the requested
# scenes into data/raw/mipnerf360/<scene>/. There is no per-scene download.
#
# Usage: scripts/download_mipnerf360.sh [scene ...]    (default: garden)
#        KEEP_ZIP=1 scripts/download_mipnerf360.sh      keep the zip to extract more scenes later
set -euo pipefail
SCENES=("${@:-garden}")
DEST="$(cd "$(dirname "$0")/.." && pwd)/data/raw/mipnerf360"
ZIP="$DEST/360_v2.zip"
mkdir -p "$DEST"

# -C - resumes a partial download if this is re-run after an interruption.
curl -L -C - --fail -o "$ZIP" http://storage.googleapis.com/gresearch/refraw360/360_v2.zip

for scene in "${SCENES[@]}"; do
  unzip -q -o "$ZIP" "$scene/*" -d "$DEST"
  echo "$scene: $(ls "$DEST/$scene/images" | wc -l) images"
done

[[ "${KEEP_ZIP:-0}" == 1 ]] || rm "$ZIP"
