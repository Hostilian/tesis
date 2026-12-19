# Same environment as linux/setup.sh, for machines where Docker is preferred.
# Every input is pinned: the base image by digest (Python 3.12.5, Debian 12),
# and every Python package by version and SHA-256 (linux/requirements-linux.hashes.txt).
#
#   docker build -f linux/Dockerfile -t tesis-linux .
#   docker run --rm --network none tesis-linux          # offline tests + manifest check + soil check
#   docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/app" tesis-linux \
#       bash linux/run_all.sh --full                    # re-run both case studies into this checkout
#
# Behind a proxy that re-signs TLS, pass its CA bundle as a build secret:
#   docker build --secret id=ca_bundle,src=/path/ca.crt -f linux/Dockerfile -t tesis-linux .
FROM python:3.12.5-slim-bookworm@sha256:c24c34b502635f1f7c4e99dc09a2cbd85d480b7dcfd077198c6b5af138906390

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    MPLCONFIGDIR=/tmp/matplotlib \
    VIRTUAL_ENV=/opt/venv \
    PATH=/opt/venv/bin:$PATH

# git records the code commit in each run manifest; curl is used by check_machine.sh.
# These two come from the Debian 12 archive and are not part of any computed result.
RUN apt-get update \
    && apt-get install -y --no-install-recommends git curl ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && git config --system --add safe.directory '*'

# The venv lives outside /app so that mounting a checkout over /app keeps it.
COPY linux/requirements-linux.hashes.txt /tmp/requirements-linux.hashes.txt
RUN --mount=type=secret,id=ca_bundle,required=false \
    if [ -f /run/secrets/ca_bundle ]; then export PIP_CERT=/run/secrets/ca_bundle; fi \
    && python -m venv /opt/venv \
    && pip install -q --require-hashes --no-deps -r /tmp/requirements-linux.hashes.txt \
    && pip check \
    && python -c "import rasterio, pyproj, numpy, scipy; print('rasterio', rasterio.__version__, '| GDAL', rasterio.__gdal_version__, '| PROJ', pyproj.proj_version_str, '| numpy', numpy.__version__, '| scipy', scipy.__version__)"

WORKDIR /app
COPY . .
CMD ["bash", "linux/run_all.sh"]
