#!/usr/bin/env bash
# Downloads the Mip-NeRF 360 dataset (~ several GB) into data/raw/mipnerf360.
set -euo pipefail
DEST="$(dirname "$0")/../data/raw/mipnerf360"
mkdir -p "$DEST"
curl -L -o "$DEST/360_v2.zip" http://storage.googleapis.com/gresearch/refraw360/360_v2.zip
unzip -q "$DEST/360_v2.zip" -d "$DEST" && rm "$DEST/360_v2.zip"
