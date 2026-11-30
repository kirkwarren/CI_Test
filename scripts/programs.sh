#!/usr/bin/env bash
# Bundle + run the portfolio-level program lab (same esbuild pattern as lab.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
npx esbuild scripts/programs-src.mjs --bundle --platform=node --format=cjs \
  --outfile=node_modules/.cache/programs.bundle.cjs --log-level=warning
node node_modules/.cache/programs.bundle.cjs
