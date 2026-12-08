#!/usr/bin/env bash
# Build the book against the local brand/ folder instead of the pinned release on jsDelivr,
# so brand edits can be checked before a tag is cut. Serves the result on http://127.0.0.1:8768.
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
tmp=$(mktemp -d)
trap 'kill $(jobs -p) 2>/dev/null; rm -rf "$tmp"' EXIT
git -C "$repo" ls-files -co --exclude-standard | tar -C "$repo" -cf - -T - | tar -C "$tmp" -xf -
grep -rlI "cdn.jsdelivr.net/gh/scverse/guide-template@" "$tmp/brand" "$tmp/jupyter-book" \
  | xargs sed -i.bak -E 's#https://cdn.jsdelivr.net/gh/scverse/guide-template@[^/]+/#http://127.0.0.1:8767/#g'
python3 -m http.server 8767 --directory "$tmp" >/dev/null 2>&1 &
sleep 1
(cd "$tmp" && make dropdown && make build)
echo "Serving http://127.0.0.1:8768 (Ctrl-C to stop)"
python3 -m http.server 8768 --directory "$tmp/jupyter-book/_build/html"
