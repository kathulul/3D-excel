#!/usr/bin/env bash
# Build dist/second-brain.zip for upload to claude.ai / Cowork / Desktop. Refuses to build if tests fail.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m unittest discover -s second-brain/tests -q
rm -rf dist && mkdir -p dist
zip -qr dist/second-brain.zip second-brain -x 'second-brain/tests/*' '*__pycache__*' '*.pyc' '*graphify-out*'  # top-level entry must be the skill folder
echo "built dist/second-brain.zip ($(unzip -l dist/second-brain.zip | tail -1 | awk '{print $2}') files)"
