"""T41: Alqueva scene-pair sensitivity (all cloud-free Jul-Sep 2018 x 2025 pairs).

Run from the repo root (Hostilian/tesis 8280ef0 + T24 series):
    python /path/to/T41_scripts/t41.py OUT_DIR

Uses the repo's own sensitivity runner (pipeline/run_sensitivity.py: Loader,
run_variant, which mirrors `run_case_study.py run` without figures) so every
pair is processed exactly like the published run. Rule: T41_scene_rule.md.
"""
from __future__ import annotations

import csv
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import numpy as np

REPO = Path.cwd()
sys.path.insert(0, str(REPO))
from pipeline import run_sensitivity as rs  # noqa: E402
from pipeline.src import case_study as cs  # noqa: E402
from pipeline.src import robustness as rb  # noqa: E402
from pipeline.src import sensitivity as sv  # noqa: E402

CASE = "alqueva_olive"
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
BASE = rs.base_config(CASE)
BBOX = BASE["bbox"]
TILE, ORBIT = "29SNC", "037"
PUB_CB, PUB_CA = BASE["control_before_item"], BASE["control_after_item"]
D = lambda r: date.fromisoformat(str(r["datetime"])[:10])  # noqa: E731


def dedup(rows):
    best = {}
    for r in rows:
        if r["mgrs_tile"] != TILE or str(r["relative_orbit"]) != ORBIT:
            continue
        k = D(r)
        v = (str(r["processing_baseline"]), int(r["id"].split("_")[3]))
        if k not in best or v > best[k][0]:
            best[k] = (v, r)
    return sorted((b[1] for b in best.values()), key=D)


loader = rs.Loader(REPO / "out" / "sensitivity" / "_cache")
listing = {}
for y in (2018, 2025):
    rows = dedup(cs.discover_items(BBOX, f"{y}-07-01", f"{y}-09-30", 100.0))
    listing[y] = [
        dict(id=r["id"], date=str(D(r)), cloud=float(r["eo_cloud_cover"]),
             baseline=str(r["processing_baseline"])) for r in rows
    ]
cands = {y: [r for r in listing[y] if r["cloud"] < 1.0] for y in listing}

# control pair per 2025 candidate (repo rule, run_sensitivity._scene_rule)
controls = {}
for r in cands[2025]:
    a = date.fromisoformat(r["date"])
    rows = cs.discover_items(BBOX, str(a - timedelta(45)), str(a + timedelta(30)), 5.0)
    c = sv.pick_scene(rows, a - timedelta(20), TILE, ORBIT, exclude=[r["id"]])
    controls[r["id"]] = c["id"]

ids = [r["id"] for y in cands for r in cands[y]] + list(controls.values())
loader.add(ids)
grid = cs.reference_grid(loader.meta[BASE["before_item"]], BBOX)
idx, scl = BASE["index"], BASE["valid_scl"]
with ThreadPoolExecutor(6) as ex:  # warm the disk cache in parallel
    list(ex.map(lambda i: loader.observation(i, grid, idx, scl), dict.fromkeys(ids)))

total = grid.width * grid.height
for y in cands:
    for r in cands[y]:
        o = loader.observation(r["id"], grid, idx, scl)
        r["box_valid_share"] = float(o.valid.sum() / total)
        r["eligible"] = r["box_valid_share"] >= 0.95
        r["main_set"] = r["eligible"] and r["baseline"].startswith("05.")
json.dump({"listing": listing, "candidates": cands, "controls": controls},
          open(OUT / "T41_candidates.json", "w"), indent=1)

cos = rs.cos_for(CASE, BBOX, grid)
pub = rs.published(CASE)
base = rs.run_variant(loader, BASE, "published")
assert rs.reproduces(base, pub), "published config does not reproduce"
T_PUB = float(pub["threshold"])
FINE = rb.union_grid(BASE["thresholds"], rb.grid_values(0.05, 1.0, 0.025))  # published fine grid step, extended to 1.0


def scores(v, inc):
    ref, dom, _ = rb.reference_definition(idx, cos, np.isfinite(v.delta))
    c = rb.confusion(inc, ref, dom)
    return c["precision"], c["recall"], c["f1"]


rows_out = []
b18 = [r for r in cands[2018] if r["eligible"]]
a25 = [r for r in cands[2025] if r["eligible"]]
for b in b18:
    for a in a25:
        cfg = dict(BASE, before_item=b["id"], after_item=a["id"],
                   control_before_item=controls[a["id"]], control_after_item=a["id"])
        cfg.pop("seasonal_item", None)
        v = rs.run_variant(loader, cfg, f"{b['date']}->{a['date']}", fallback_grid=FINE)
        s = v.summary
        p, rc, f1 = scores(v, v.inc)
        # same pair, published control pair -> threshold 0.30
        fx, inc_fx, dec_fx = sv.change_summary(
            v.delta, base.control, v.joint, v.water, T_PUB, BASE["min_patch_ha"],
            grid.pixel_size ** 2, True)
        pf, rf, f1f = scores(v, inc_fx)
        rows_out.append(dict(
            before=b["date"], after=a["date"], before_id=b["id"], after_id=a["id"],
            before_pb=b["baseline"], main_set=b["main_set"] and a["main_set"],
            control_before=controls[a["id"]][11:19], status=s["status"],
            joint_valid=round(s["joint_valid_fraction"], 4),
            raw_median_delta=round(s["raw_median_delta_main"], 4),
            control_p99=round(s["control_abs_delta_p99_continuous"], 4),
            threshold=s["threshold"], config_grid_failed="fallback" in s["threshold_rule"],
            inc_ha=round(s["increase_area_ha"], 2), dec_ha=round(s["decrease_area_ha"], 2),
            inc_patches=s["increase_patches_ge_min"], dec_patches=s["decrease_patches_ge_min"],
            f1=round(f1, 4), precision=round(p, 4), recall=round(rc, 4),
            inc_jaccard_pub=round(rb.mask_overlap(base.inc, v.inc)["jaccard"] or 0, 3),
            dec_jaccard_pub=round(rb.mask_overlap(base.dec, v.dec)["jaccard"] or 0, 3),
            fixedctrl_inc_ha=round(fx["increase_area_ha"], 2),
            fixedctrl_dec_ha=round(fx["decrease_area_ha"], 2),
            fixedctrl_f1=round(f1f, 4), fixedctrl_precision=round(pf, 4),
            fixedctrl_recall=round(rf, 4),
            fixedctrl_inc_jaccard_pub=round(rb.mask_overlap(base.inc, inc_fx)["jaccard"] or 0, 3),
        ))
        print(rows_out[-1])

with open(OUT / "T41_pairs.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows_out[0]))
    w.writeheader()
    w.writerows(rows_out)
json.dump({"git": rs.git_state(), "env": cs.environment_versions(),
           "published_reproduced": True, "published": pub, "run_at": cs.utc_now(),
           "cos_retrieved_at": getattr(cos, "retrieved_at", None)},
          open(OUT / "T41_run.json", "w"), indent=1, default=str)
