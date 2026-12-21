"""T45 step 1: read blue/red/nir/swir16 + SCL for the 11 T36 layers on a case's published grid.

Usage: python -I t45_fetch.py <repo> <case_config.json> <T20_run.json> <outdir>
Writes <outdir>/<case_id>_bands.npz (uint16-free float32 reflectance per layer/band, NaN = invalid SCL,
SCL water on the published pair) and <outdir>/<case_id>_fetch.json.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(sys.argv[1]).resolve()
CFG = json.loads(Path(sys.argv[2]).read_text())
T20RUN = json.loads(Path(sys.argv[3]).read_text())
OUT = Path(sys.argv[4]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402

T0 = time.time()
VALID = CFG["valid_scl"]
layers = {"pub2018": CFG["before_item"], "pub2025": CFG["after_item"], "may2025": CFG["seasonal_item"]}
for y, p in T20RUN["picked"].items():
    layers[f"ann{y}"] = p["id"]
items = cs.fetch_items(sorted(set(layers.values())))
meta = {k: cs.item_metadata(v) for k, v in items.items()}
grid = cs.reference_grid(meta[CFG["before_item"]], CFG["bbox"])
log = {"case_id": CFG["case_id"], "bbox": CFG["bbox"], "grid": grid.as_dict(), "layers": {},
       "commit": cs.git_state(REPO)}
arrs = {}
for name, iid in layers.items():
    m = meta[iid]
    obs = cs.load_observation(m, grid, "bsi", VALID)
    for b in ("blue", "red", "nir", "swir16"):
        arrs[f"{name}_{b}"] = np.where(obs.valid, obs.bands[b], np.nan).astype("float32")
    arrs[f"{name}_valid"] = obs.valid
    if name in ("pub2018", "pub2025"):
        arrs[f"water_{name}"] = obs.scl == 6
    log["layers"][name] = {
        "item": iid,
        "processing_baseline": m["processing_baseline"],
        "boa_offset_applied": m["earthsearch_boa_offset_applied"],
        "offsets": {b: m["assets"][b]["offset"] for b in ("blue", "red", "nir", "swir16")},
        "hrefs": {b: m["assets"][b]["href"] for b in ("blue", "red", "nir", "swir16", "scl")},
        "valid_share": float(obs.valid.mean()),
    }
    print(name, iid, round(float(obs.valid.mean()), 4), flush=True)
np.savez_compressed(OUT / f"{CFG['case_id']}_bands.npz", **arrs)
log["runtime_s"] = round(time.time() - T0, 1)
log["versions"] = cs.environment_versions()
(OUT / f"{CFG['case_id']}_fetch.json").write_text(json.dumps(log, indent=1, default=str))
print("done", log["runtime_s"])
