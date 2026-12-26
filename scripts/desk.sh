#!/usr/bin/env bash
# One-person desk. Paper only: nothing here can place an order.
#   desk.sh ideas    judge data/desk/ideas.json, log every try, write DESK.md
#   desk.sh search   judge all 2,000 rules on every asset (raises the bar for good)
#   desk.sh noise    check the judge itself on random and planted-edge markets
set -euo pipefail
cd "$(dirname "$0")/.."
out="node_modules/.cache/desk.$$.cjs"
trap 'rm -f "$out"' EXIT
npx esbuild scripts/desk-src.mjs --bundle --platform=node --format=cjs --outfile="$out" --log-level=warning
node "$out" "$@"
