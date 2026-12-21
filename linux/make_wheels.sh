#!/usr/bin/env bash
# Run on a Linux computer WITH internet (same Python version as the target,
# 3.12). Downloads every package into linux/wheels/ so that setup.sh can
# install them later on a machine without internet. Copy the whole project
# folder, including linux/wheels/, to that machine.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
"$PY" -m pip download -d linux/wheels --only-binary=:all: \
  --require-hashes --no-deps -r linux/requirements-linux.hashes.txt
du -sh linux/wheels
