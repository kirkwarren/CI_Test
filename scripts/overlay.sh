#!/usr/bin/env bash
# Bundle + run the overlay study (same esbuild pattern as lab.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
npx esbuild scripts/overlay-src.mjs --bundle --platform=node --format=cjs \
  --outfile=node_modules/.cache/overlay.bundle.cjs --log-level=warning
node node_modules/.cache/overlay.bundle.cjs
