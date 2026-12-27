#!/usr/bin/env bash
# Bundle + run the holder studies (same esbuild pattern as lab.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
npx esbuild scripts/holder-src.mjs --bundle --platform=node --format=cjs \
  --outfile=node_modules/.cache/holder.bundle.cjs --log-level=warning
node node_modules/.cache/holder.bundle.cjs
