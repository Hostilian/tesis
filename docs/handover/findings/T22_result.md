# T22 Pin and containerise the pipeline environment

**Status:** done, delivered as two `git am` patches (GitHub is not linked to this project, so nothing was pushed). Both case studies reproduce exactly inside the pinned container.

## What I changed, and why it builds on the existing kit

The repository already had a Linux kit (`linux/`): a version-only constraints lock, a Dockerfile with an unpinned base image, and a workflow that ran only when `linux/` changed. I hardened that kit instead of adding a second environment next to it.

| File | Change |
|---|---|
| `linux/requirements-linux.hashes.txt` (new) | Every package, direct and transitive, at the versions of `requirements-linux.lock`, with the SHA-256 of each published file: 47 packages, 1,128 hashes (uv 0.11.32 `pip compile`). |
| `linux/Dockerfile` | Base `python:3.12.5-slim-bookworm@sha256:c24c34b5…6390` (same Python as the published runs). Installs with `--require-hashes --no-deps`, then `pip check`. Venv in `/opt/venv`, so mounting a checkout over `/app` no longer hides it (the old README command would have lost the venv). |
| `linux/setup.sh`, `linux/make_wheels.sh` | Install or download from the hash list. |
| `linux/check_lock.py` (new) | Fails if the hash list and the lock disagree, or a direct requirement is missing. Uses only the standard library. |
| `linux/check_manifests.py` (new) | Recomputes the SHA-256 of every output listed in each public manifest, and checks run ids, status and the absence of tokens. Uses only the standard library and runs offline. |
| `linux/run_all.sh` | Runs both checks first. It works with the image's environment as well as with `.venv-linux`. |
| `.dockerignore` (new) | Keeps venvs, outputs and private folders out of the image. |
| `.github/workflows/reproducibility.yml` (new) | Runs on every push to main and every PR. First the lock and manifest checks, then `docker build` and `docker run --network none` (tests and soil check with no network). A manual "full" option re-runs both cases live in the image and runs `compare_results.py`. Actions are pinned by SHA, the same SHAs the other workflows use. |

Patches: `T22_container/0001-Pin-the-Linux-kit-…patch`, `T22_container/0002-Add-Reproducibility-workflow-…patch`. Base commit `8280ef0`. I checked that they apply with `git am` on a fresh clone.

## Verification (19 Dec 2026, Linux x86_64, 4 cores)

**Environment inside the container** now matches the published manifests field for field: Python 3.12.5, numpy 2.2.2, scipy 1.15.3, rasterio 1.5.0 (GDAL 3.12.1), pystac-client 0.8.6, pyproj 3.7.2 (PROJ 9.5.1), matplotlib 3.11.0. The earlier T01/T11 reruns used Python 3.13 and pyproj 3.8.0.

**Offline run** (`docker run --rm --network none`): lock check PASS, manifest check PASS (10 of 10 outputs per case), 703 tests passed and 1 skipped, soil demo PASS, soil power PASS. See `T22_container/offline_run_summary.md`.

**Case-study reruns in the container** (live Earth Search reads, outputs written to a throwaway copy of the repo, not to the public files):

| Case | Run id | Threshold | Increase (ha) | Decrease (ha) | Published | Independent check |
|---|---|---|---|---|---|---|
| Alqueva | `alqueva_olive-20261219T230222Z` | 0.30 | 2,260.19 | 372.39 | 2,260.19 / 372.39 | ALL MATCH |
| Neves-Corvo | `neves_corvo_mine-20261219T230250Z` | 0.05 | 326.99 | 284.22 | 326.99 / 284.22 | ALL MATCH |

These are **observation-derived results**. I compared `results.json`, `reference_cos.json`, `robustness.json` and `independent_check.json` with the committed files using `compare_results.walk` at relative tolerance 1e-9: 8 files, **0 differences**. `sensitivity.csv` is byte-identical for both cases. `patches.geojson` differs only in `run_id`. The PNG and JPG outputs differ at the byte level. I didn't check them pixel by pixel. Run times were 21.0 s and 12.7 s. Logs and regenerated JSON are in `T22_container/`.

I edited no outputs by hand. The public files in the patches are untouched, and `check_manifests.py` passes on the patched tree.

## Limits

- **apt step not exercised here.** This sandbox can't reach `deb.debian.org`, so I built the image with the `git`/`curl` apt step removed. Everything else was identical. Because of that, the rerun manifests show commit `unknown`. The full Dockerfile will build on GitHub's runners, and the first CI run will confirm it.
- `git`, `curl` and `ca-certificates` are unpinned Debian packages. They record provenance and test connectivity, and they don't touch any number.
- I didn't rerun `run_robustness.py` or `evaluate-cos`. The workflow's "full" option does both.
- The soil demo takes about 10 minutes on 4 cores, so the offline CI job takes about 12 minutes.
- The hash list covers Linux only. `colorama` and `tzdata` stay in the lock for Windows.
