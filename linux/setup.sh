#!/usr/bin/env bash
# One-time setup: a private Python environment inside the project folder.
# Needs no admin rights. Usage (from the project folder): bash linux/setup.sh
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
"$PY" -m venv .venv-linux
# shellcheck disable=SC1091
. .venv-linux/bin/activate
# requirements-linux.hashes.txt pins every package (direct and transitive) to the
# versions behind the published results, with the SHA-256 of each file.
HASHES=linux/requirements-linux.hashes.txt
if [ -d linux/wheels ] && ls linux/wheels/*.whl >/dev/null 2>&1; then
  # No internet: install from packages fetched earlier with linux/make_wheels.sh
  python -m pip install --no-index --find-links linux/wheels --require-hashes --no-deps -r "$HASHES" -q
else
  python -m pip install --require-hashes --no-deps -r "$HASHES" -q
fi
python -m pip check
python -c "import rasterio, pystac_client, sklearn; print('environment ready: rasterio', rasterio.__version__, '| scikit-learn', sklearn.__version__)"
