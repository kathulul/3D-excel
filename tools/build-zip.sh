#!/usr/bin/env bash
# Build dist/<skill>.zip for upload to claude.ai / Cowork / Desktop. Usage: tools/build-zip.sh [skill ...] (default: all). Refuses if tests fail.
set -euo pipefail
cd "$(dirname "$0")/.."
skills=("$@"); [ ${#skills[@]} -eq 0 ] && skills=(second-brain confluence-graph)
mkdir -p dist
for s in "${skills[@]}"; do
  python3 -m unittest discover -s "$s/tests" -q
  rm -f "dist/$s.zip"
  zip -qr "dist/$s.zip" "$s" -x "$s/tests/*" '*__pycache__*' '*.pyc' '*graphify-out*'  # top-level entry must be the skill folder
  echo "built dist/$s.zip ($(du -h "dist/$s.zip" | cut -f1))"
done
