"""T36 step 1: read every NDVI layer needed by T36_rule.md on the published Alqueva grid.

Usage: python -I t36_fetch.py <repo> <T20_run.json> <outdir>
Writes <outdir>/T36_stack.npz (float32 NDVI, NaN = invalid; B08 2025; SCL water on the published pair)
and <outdir>/T36_fetch.json (items, baselines, offsets, valid shares, timings).
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(sys.argv[1]).resolve()
T20RUN = json.loads(Path(sys.argv[2]).read_text())
OUT = Path(sys.argv[3]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402

T0 = time.time()
CFG = json.loads((REPO / "pipeline/case_studies/alqueva_olive.json").read_text())
VALID = CFG["valid_scl"]
layers = {
    "pub2018": CFG["before_item"],
    "pub2025": CFG["after_item"],
    "may2025": CFG["seasonal_item"],
}
for y, p in T20RUN["picked"].items():
    layers[f"ann{y}"] = p["id"]

items = cs.fetch_items(sorted(set(layers.values())))
meta = {k: cs.item_metadata(v) for k, v in items.items()}
grid = cs.reference_grid(meta[CFG["before_item"]], CFG["bbox"])
log = {"grid": grid.as_dict(), "layers": {}, "commit": cs.git_state(REPO)}
arrs = {}
for name, iid in layers.items():
    m = meta[iid]
    obs = cs.load_observation(m, grid, "ndvi", VALID)
    arrs[name] = np.where(obs.valid, obs.index, np.nan).astype("float32")
    if name in ("pub2018", "pub2025"):
        arrs[f"water_{name}"] = obs.scl == 6
    if name == "pub2025":
        arrs["nir_pub2025"] = obs.bands["nir"].astype("float32")
    if name == "pub2018":
        arrs["nir_pub2018"] = obs.bands["nir"].astype("float32")
    log["layers"][name] = {
        "item": iid,
        "processing_baseline": m["processing_baseline"],
        "boa_offset_applied": m["earthsearch_boa_offset_applied"],
        "offsets": {b: m["assets"][b]["offset"] for b in ("red", "nir")},
        "hrefs": {b: m["assets"][b]["href"] for b in ("red", "nir", "scl")},
        "valid_share": float(obs.valid.mean()),
    }
    print(name, iid, round(float(obs.valid.mean()), 4), flush=True)
np.savez_compressed(OUT / "T36_stack.npz", **arrs)
log["runtime_s"] = round(time.time() - T0, 1)
log["python"] = sys.version
log["versions"] = cs.environment_versions()
(OUT / "T36_fetch.json").write_text(json.dumps(log, indent=1, default=str))
print("done", log["runtime_s"])
