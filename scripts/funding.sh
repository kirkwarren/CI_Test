#!/usr/bin/env bash
# Bundle + run the funding study (same esbuild pattern as lab.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
npx esbuild scripts/funding-src.mjs --bundle --platform=node --format=cjs \
  --outfile=node_modules/.cache/funding.bundle.cjs --log-level=warning
node node_modules/.cache/funding.bundle.cjs
