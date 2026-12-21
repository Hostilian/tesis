"""T50 step 2: read the T41 main-set scenes (6 x 2018, 14 x 2025) on both boxes' published grids.

Usage: python -I t50_fetch_dates.py <repo> <outdir>
Writes <outdir>/<case>_dates.npz (blue/red/nir/swir16 float32 NaN=invalid, valid, water per date) and <case>_dates.json
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HO  # noqa: E402

REPO, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
sys.path.insert(0, str(REPO / "pipeline" / "src"))
import case_study as cs  # noqa: E402

cand = json.loads((HO / "T41_data/T41_candidates.json").read_text())["candidates"]
ids = [c["id"] for y in ("2018", "2025") for c in cand[y] if c["main_set"]]
items = cs.fetch_items(sorted(ids))
meta = {k: cs.item_metadata(v) for k, v in items.items()}
for cfgp in (REPO / "pipeline/case_studies/alqueva_olive.json", HO / "T10_data/alentejo_box2.json"):
    cfg = json.loads(Path(cfgp).read_text())
    fj = json.loads((OUT / f"{cfg['case_id']}_fetch.json").read_text())
    T0 = time.time()
    grid = cs.reference_grid(meta[cfg["before_item"]] if cfg["before_item"] in meta else cs.item_metadata(cs.fetch_items([cfg["before_item"]])[cfg["before_item"]]), cfg["bbox"])
    assert grid.as_dict() == fj["grid"], "grid differs from T45"
    arrs, log = {}, {}
    for iid in ids:
        obs = cs.load_observation(meta[iid], grid, "bsi", cfg["valid_scl"])
        d = iid.split("_")[2]
        for b in ("blue", "red", "nir", "swir16"):
            arrs[f"{d}_{b}"] = np.where(obs.valid, obs.bands[b], np.nan).astype("float32")
        arrs[f"{d}_valid"] = obs.valid
        arrs[f"{d}_water"] = obs.scl == 6
        log[d] = {"item": iid, "pb": meta[iid]["processing_baseline"], "valid_share": float(obs.valid.mean())}
        print(cfg["case_id"], iid, round(float(obs.valid.mean()), 4), flush=True)
    np.savez(OUT / f"{cfg['case_id']}_dates.npz", **arrs)
    (OUT / f"{cfg['case_id']}_dates.json").write_text(json.dumps({"dates": log, "runtime_s": round(time.time() - T0)}, indent=1))
