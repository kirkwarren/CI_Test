#!/usr/bin/env bash
# Bundle + run the models study (same esbuild pattern as lab.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
npx esbuild scripts/models-src.mjs --bundle --platform=node --format=cjs \
  --outfile=node_modules/.cache/models.bundle.cjs --log-level=warning
node node_modules/.cache/models.bundle.cjs
