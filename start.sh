#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
export PYTHONPATH=.
exec python3 core/app.py "$@"
