"""T47 step 1: annual August NDVI (T20 scenes) on the pilot window W of tile 29SNC.

Usage: python -I t47_fetch.py <repo> <T20_run.json> <outdir>
Writes <outdir>/T47_stack.npz (int16 NDVI*10000, -32768 = invalid; water masks 2018/2025) and T47_fetch.json.
"""
import json, sys, time
from pathlib import Path
import numpy as np

REPO = Path(sys.argv[1]).resolve()
T20 = json.loads(Path(sys.argv[2]).read_text())
OUT = Path(sys.argv[3]).resolve(); OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402
import rasterio
from rasterio.transform import Affine

X0, X1, Y0, Y1 = 560000.0, 609780.0, 4190220.0, 4250000.0
T0 = time.time()
ids = {y: p["id"] for y, p in T20["picked"].items()}
items = cs.fetch_items(sorted(ids.values()))
meta = {k: cs.item_metadata(v) for k, v in items.items()}
m0 = meta[ids["2018"]]
with cs._gdal_env(), rasterio.open(m0["assets"]["red"]["href"]) as ds:
    crs = ds.crs
W, H = int((X1 - X0) / 10), int((Y1 - Y0) / 10)
grid = cs.Grid(crs, Affine(10, 0, X0, 0, -10, Y1), W, H, (X0, Y0, X1, Y1))
log = {"window_utm29n": [X0, Y0, X1, Y1], "width": W, "height": H, "layers": {}, "commit": cs.git_state(REPO)}
arrs = {}
for y in sorted(ids):
    t = time.time()
    m = meta[ids[y]]
    obs = cs.load_observation(m, grid, "ndvi", [4, 5, 6])
    v = np.where(obs.valid, np.round(np.clip(obs.index, -1, 1) * 10000), -32768).astype("int16")
    arrs[f"ndvi{y}"] = v
    if y in ("2018", "2025"):
        arrs[f"water{y}"] = obs.scl == 6
    log["layers"][y] = {"item": ids[y], "processing_baseline": m["processing_baseline"],
                        "boa_offset_applied": m["earthsearch_boa_offset_applied"],
                        "offsets": {b: m["assets"][b]["offset"] for b in ("red", "nir")},
                        "hrefs": {b: m["assets"][b]["href"] for b in ("red", "nir", "scl")},
                        "valid_share": float(obs.valid.mean()), "read_s": round(time.time() - t, 1)}
    print(y, ids[y], round(float(obs.valid.mean()), 4), round(time.time() - t, 1), flush=True)
    del obs
np.savez_compressed(OUT / "T47_stack.npz", **arrs)
log["runtime_s"] = round(time.time() - T0, 1)
log["python"] = sys.version
log["versions"] = cs.environment_versions()
(OUT / "T47_fetch.json").write_text(json.dumps(log, indent=1, default=str))
print("done", log["runtime_s"])
