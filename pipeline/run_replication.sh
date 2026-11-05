#!/usr/bin/env bash
# Build the pinned R image and knit one notebook of the original package.
# Usage: pipeline/run_replication.sh [Notebook]      (default DiffInDiffBorusyak)
# Env:   CURSOR_PKG  folder containing notebooks/ and data/
#        SNAPSHOT    package snapshot date (default 2024-09-01). A non-default date gets its
#                    own image tag and its own output folder, replication/out_<date>/, so
#                    sensitivity runs never overwrite the main run.
set -euo pipefail
export MSYS_NO_PATHCONV=1
nb="${1:-DiffInDiffBorusyak}"
snap="${SNAPSHOT:-2024-09-01}"
root="$(cd "$(dirname "$0")/.." && pwd -W 2>/dev/null || pwd)"
pkg="${CURSOR_PKG:-C:/Users/sahee/OneDrive/Desktop/CursorStudy/CursorStudy}"
if [ "$snap" = "2024-09-01" ]; then
  tag="cc-study-r:4.3.3"; out="$root/replication/out"
else
  tag="cc-study-r:4.3.3-$snap"; out="$root/replication/out_$snap"
fi
mkdir -p "$out"
docker build --build-arg "SNAPSHOT=$snap" -f "$root/docker/Dockerfile.r" -t "$tag" "$root"
docker run --rm -v "$pkg:/pkg:ro" -v "$out:/out" "$tag" "$nb"
