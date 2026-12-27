#!/usr/bin/env bash
# Bundle + run the twelve-gate strategy hunt (same esbuild pattern as lab.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
npx esbuild scripts/hunt-src.mjs --bundle --platform=node --format=cjs \
  --outfile=node_modules/.cache/hunt.bundle.cjs --log-level=warning
node node_modules/.cache/hunt.bundle.cjs
