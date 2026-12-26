#!/usr/bin/env bash
# Bundle + run the hiring-gate study (same esbuild pattern as lab.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
npx esbuild scripts/hedgefund-src.mjs --bundle --platform=node --format=cjs \
  --outfile=node_modules/.cache/hedgefund.bundle.cjs --log-level=warning
node node_modules/.cache/hedgefund.bundle.cjs
