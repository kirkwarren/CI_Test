#!/usr/bin/env bash
# Bundle + run the combined book (same esbuild pattern as lab.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
npx esbuild scripts/bestof-src.mjs --bundle --platform=node --format=cjs \
  --outfile=node_modules/.cache/bestof.bundle.cjs --log-level=warning
node node_modules/.cache/bestof.bundle.cjs
