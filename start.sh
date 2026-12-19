#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
export PYTHONPATH=.
export QTWEBENGINE_CHROMIUM_FLAGS="--disable-gpu-vsync --num-raster-threads=4"
exec python3 core/app.py "$@"
