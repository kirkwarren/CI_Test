#!/usr/bin/env bash
# Bundle + run the company-accounts study (same esbuild pattern as lab.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
npx esbuild scripts/fundamentals-src.mjs --bundle --platform=node --format=cjs \
  --outfile=node_modules/.cache/fundamentals.bundle.cjs --log-level=warning
node node_modules/.cache/fundamentals.bundle.cjs
