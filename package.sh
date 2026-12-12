#!/usr/bin/env bash
set -euo pipefail
rm -rf build && mkdir -p build/pkg
python -m pip install -r requirements.txt --target build/pkg --no-compile \
  --platform manylinux2014_aarch64 --implementation cp --python-version 3.13 \
  --only-binary=:all: --quiet
cp main.py build/pkg/
find build/pkg -name "__pycache__" -type d -prune -exec rm -rf {} +
find build/pkg -name "*.pyc" -delete
(cd build/pkg && zip -qr ../agent.zip .)
ls -lh build/agent.zip
unzip -l build/agent.zip | grep -ciE "pycache|\.pyc" || true
