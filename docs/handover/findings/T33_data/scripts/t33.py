"""T33: threshold robustness (T15-style) and block-bootstrap areas (T06-style) on the combined code.

Runs on one case at a time, so the second Alentejo box and Alqueva are scored with identical code:

    REPO=<tesis checkout with T24 series> python -I t33.py <case_id> <outdir>

Inputs: the case config, the case's freshly regenerated manifest.json (item hrefs/scale/offset),
results.json (grid check) and reference_cos2018v4/2025v1.geojson (COS, fetched by evaluate-cos).
Extra STAC items (second pair, sweep pairs) come from Earth Search with cs.fetch_items.

Rules (same set and names as T15_threshold_robustness.md). Water handling follows the combined code:
the control p99 drops SCL water on either control date (mask_control_water), so every "_nw" rule is the
current published rule family; "with water" variants are kept for continuity with T10/T15.
  R0   published pair, water excluded (the CLI rule now)       R0w same, water included (8280ef0 rule)
  R1a  median of leave-one-block-out (1 km) p99s               R1b lowest LOBO p99
  R2b  drop blocks whose own p99 > Q3+3*IQR of block p99s      R2c drop top 5 % of blocks by control flags
  R3   median over blocks (>= 5,000 valid px) of block p99
  R4   2018 mirror pair S2A_..20180729 -> S2A_..20180818, water excluded   R4w with water
  R5   both pairs pooled (water excluded)                      R6 max of the two
  R10  median of the block-bootstrap p99 (121-ish blocks, 2,000 reps, seed 1)
Areas: T06 method. Flags on the full grid at the threshold, 1 km blocks drawn with replacement
(as many as there are), flagged pixels summed, 2,000 replicates, seed 1; plus a pixel bootstrap.
"""
import csv, json, os, platform, sys, time
from pathlib import Path
import numpy as np

REPO = Path(os.environ["REPO"])
sys.path.insert(0, str(REPO))
from pipeline.src import case_study as cs  # noqa: E402
from pipeline.src import reference_cos as rc  # noqa: E402
from pipeline.src import robustness as rb  # noqa: E402

CASE, OUT = sys.argv[1], Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
CACHE = Path(os.environ.get("T33_CACHE", "/tmp/w33/cache")) / CASE
CACHE.mkdir(parents=True, exist_ok=True)
T0 = time.time()
PUB = REPO / "docs/case-study/data" / CASE
cfg = cs.CaseStudyConfig.from_file(REPO / f"pipeline/case_studies/{CASE}.json")
res = json.loads((PUB / "results.json").read_text())
man = json.loads((PUB / "manifest.json").read_text())
meta = {m["id"]: m for m in man["inputs"]}
grid = cs.reference_grid(meta[cfg.before_item], cfg.bbox)
assert grid.as_dict()["width"] == res["aoi"]["grid"]["width"] and grid.as_dict()["height"] == res["aoi"]["grid"]["height"]
GRID = sorted(cfg.thresholds)
SB, SA = "S2A_29SNC_20180729_1_L2A", "S2A_29SNC_20180818_1_L2A"
SWEEP = [("S2B_29SNC_20180803_1_L2A", SA), ("S2A_29SNC_20180808_1_L2A", SA), (SB, SA),
         (cfg.control_before_item, cfg.control_after_item),
         ("S2A_29SNC_20250803_0_L2A", cfg.after_item), ("S2C_29SNC_20250811_0_L2A", cfg.after_item),
         ("S2A_29SNC_20250813_0_L2A", cfg.after_item)]

_obs = {}
def obs(iid):
    if iid in _obs:
        return _obs[iid]
    f = CACHE / f"{iid}.npz"
    if f.exists():
        z = np.load(f); o = (z["idx"], z["valid"], z["scl"])
    else:
        m = meta.get(iid) or cs.item_metadata(cs.fetch_items([iid])[iid])
        ob = cs.load_observation(m, grid, cfg.index, cfg.valid_scl)
        o = (ob.index, ob.valid, ob.scl)
        np.savez(f, idx=o[0], valid=o[1], scl=o[2])
    _obs[iid] = o
    return o

def pair(b, a):
    ib, vb, sb = obs(b); ia, va, sa = obs(a)
    d, j = cs.difference(ib, ia, vb, va)
    dw, nw = cs.mask_control_water(d, sb, sa, True)
    return d, dw, nw

def snap(p):
    for t in GRID:
        if t >= p:
            return float(t)
    return float("nan")

def p99(d):
    return float(np.percentile(np.abs(d[np.isfinite(d)]), 99))

# ---- main pair, exactly as the CLI ----
ib, vb, sb_ = obs(cfg.before_item); ia, va, sa_ = obs(cfg.after_item)
delta, joint = cs.difference(ib, ia, vb, va)
water = cs.water_either(obs(cfg.before_item)[2], obs(cfg.after_item)[2])
control_w, control, ctrl_water_px = pair(cfg.control_before_item, cfg.control_after_item)
t_cli, rule_cli = cs.resolve_threshold(cfg.primary_threshold, cfg.thresholds, control)
assert abs(t_cli - res["threshold"]["value"]) < 1e-12, (t_cli, res["threshold"])
min_px = max(1, int(np.ceil(cfg.min_patch_ha * 10_000 / grid.pixel_size ** 2)))

def flags(t):
    inc, dec = cs.flag_changes(delta, t)
    if bool(cfg.extra.get("exclude_water_from_change", False)):
        inc &= ~water; dec &= ~water
    return cs.keep_patches_ge(inc, min_px), cs.keep_patches_ge(dec, min_px)

inc0, dec0 = flags(t_cli)
assert round(inc0.sum() / 100, 2) == res["change"]["increase_area_ha"], inc0.sum()
assert round(dec0.sum() / 100, 2) == res["change"]["decrease_area_ha"], dec0.sum()

# ---- COS ----
cosd = {}
for year, (coll, prefix) in rc.COLLECTIONS.items():
    feats = json.loads((PUB / f"reference_{coll}.geojson").read_text())["features"]
    r, codes = rc.rasterize_classes(feats, prefix, grid)
    cosd[year] = (feats, prefix, r, codes)
perm = lambda c: c.startswith(rc.PERMANENT_CROP_PREFIX)
perm18 = rc.code_mask(cosd["2018"][2], cosd["2018"][3], perm)
perm25 = rc.code_mask(cosd["2025"][2], cosd["2025"][3], perm)
covered = (cosd["2018"][2] > 0) & (cosd["2025"][2] > 0)
units25 = rc.polygon_units(cosd["2025"][0], cosd["2025"][1], grid)
dom = np.isfinite(delta) & covered & ~perm18
ref = ~perm18 & perm25

_sc = {}
def score(t):
    t = round(float(t), 4)
    if t not in _sc:
        inc, dec = flags(t)
        ba = rc.binary_agreement(inc[dom], ref[dom])
        pa = rc.polygon_agreement(units25, inc & dom, ref & dom, dom, min_pixels=50)
        _sc[t] = dict(increase_ha=round(inc.sum() / 100, 2), decrease_ha=round(dec.sum() / 100, 2),
                      cos_precision=round(ba["precision"], 4), cos_recall=round(ba["recall"], 4),
                      cos_f1=round(ba["f1"], 4), cos_polygon_f1=round(pa["f1"], 4))
    return _sc[t]

pub_cos = json.loads((PUB / "reference_cos.json").read_text())
pub_f1 = pub_cos["new_permanent_crop_vs_ndvi_increase"]["pixel_level"]["f1"]

# ---- blocks ----
blk = rb.block_index(delta.shape, 100)
nb = int(blk.max()) + 1
ncol = -(-delta.shape[1] // 100)

rows = []
def add(rule, desc, p, pair_name, t=None, extra=None):
    note = ""
    if t is None:
        t = snap(p)
        if not np.isfinite(t):
            t = round(p, 2); note = "p99 above every grid value (resolve_threshold raises); scored at unsnapped p99"
    r = {"rule": rule, "description": desc, "control_pair": pair_name,
         "p99_abs_delta": round(p, 4) if np.isfinite(p) else "", "threshold": t, "note": note}
    r.update(score(t)); r.update(extra or {}); rows.append(r)

pub_pair = f"{cfg.control_before_item}->{cfg.control_after_item}"
cvalid = np.isfinite(control)
n_flag = np.bincount(blk[cvalid & (np.abs(np.nan_to_num(control)) > t_cli)], minlength=nb)
top = int(np.argmax(n_flag))
add("R0_published_no_water", "CLI rule now: control p99 over non-water pixels", p99(control), pub_pair,
    extra={"top_block": top, "top_block_share": round(float(n_flag[top] / max(n_flag.sum(), 1)), 3)})
add("R0w_published_with_water", "8280ef0 rule: control p99 incl. water", p99(control_w), pub_pair)

lobo = np.array([float(np.percentile(np.abs(control[cvalid & (blk != b)]), 99)) for b in range(nb)])
lobo_t = np.array([snap(x) for x in lobo])
lobo_counts = {str(v): int(c) for v, c in zip(*np.unique(lobo_t, return_counts=True))}
moved = [int(b) for b in np.where(lobo_t != t_cli)[0]]
add("R1a_LOBO_median", f"median of the {nb} leave-one-block-out p99s", float(np.median(lobo)), pub_pair,
    extra={"folds_by_threshold": json.dumps(lobo_counts)})
bmin = int(np.argmin(lobo))
add("R1b_LOBO_min", "lowest leave-one-block-out p99", float(lobo.min()), pub_pair, extra={"top_block": bmin})

def pooled_wo(blocks):
    keep = cvalid & ~np.isin(blk, blocks)
    return float(np.percentile(np.abs(control[keep]), 99))
bp_all = np.array([float(np.percentile(np.abs(control[cvalid & (blk == b)]), 99)) if (cvalid & (blk == b)).sum() >= 5000 else np.nan for b in range(nb)])
bq1, bq3 = np.nanpercentile(bp_all, [25, 75]); bfence = bq3 + 3 * (bq3 - bq1)
out_b = [int(b) for b in np.where(bp_all > bfence)[0]]
add("R2b_trim_blockp99_fence", f"drop blocks whose own p99 > Q3+3*IQR (fence {bfence:.4f})", pooled_wo(out_b), pub_pair,
    extra={"blocks_dropped": " ".join(map(str, out_b))})
k5 = int(np.ceil(0.05 * nb))
topk = [int(b) for b in np.argsort(n_flag)[::-1][:k5]]
add("R2c_trim_top5pct_blocks", f"drop the 5 % of blocks ({k5}) with most control flags", pooled_wo(topk), pub_pair,
    extra={"blocks_dropped": " ".join(map(str, topk))})
drop_curve = {k: round(pooled_wo([int(b) for b in np.argsort(n_flag)[::-1][:k]]), 4) for k in range(0, 11)}
bp = bp_all[np.isfinite(bp_all)]
add("R3_block_median", f"median over {bp.size} blocks of each block's p99", float(np.median(bp)), pub_pair)

c2w, c2, nw2 = pair(SB, SA)
add("R4_second_pair_no_water", "2018 mirror pair, water excluded", p99(c2), f"{SB}->{SA}")
add("R4w_second_pair_with_water", "2018 mirror pair, water included", p99(c2w), f"{SB}->{SA}")
both = np.concatenate([np.abs(control[cvalid]), np.abs(c2[np.isfinite(c2)])])
add("R5_both_pairs_pooled", "both pairs pooled, water excluded", float(np.percentile(both, 99)), "both")
add("R6_max_of_pairs", "larger of the two pairs' p99 (water excluded)", max(p99(control), p99(c2)), "both")

edges = np.arange(0, 2.0005, 0.0005)
def boot_p99(d, reps=2000, seed=1):
    ok = np.isfinite(d)
    H = np.stack([np.histogram(np.abs(d[ok & (blk == b)]), bins=edges)[0] for b in range(nb)])
    idx = np.random.default_rng(seed).integers(0, nb, size=(reps, nb))
    out = []
    for r in idx:
        c = np.cumsum(H[r].sum(0)); k = np.searchsorted(c, 0.99 * c[-1]); out.append(edges[k + 1])
    out = np.array(out)
    th = [snap(x) for x in out]
    return {"p2.5": round(float(np.percentile(out, 2.5)), 4), "p50": round(float(np.median(out)), 4),
            "p97.5": round(float(np.percentile(out, 97.5)), 4),
            "replicates_by_threshold": {str(v): int(c) for v, c in zip(*np.unique(th, return_counts=True))}}
bb = boot_p99(control)
add("R10_block_bootstrap_median", f"median of block-bootstrap p99 (95 % {bb['p2.5']:.3f}-{bb['p97.5']:.3f})", bb["p50"], pub_pair,
    extra={"folds_by_threshold": json.dumps(bb["replicates_by_threshold"])})
for t in GRID:
    if t in (0.1, 0.15, 0.2, 0.25, 0.3, 0.4):
        add(f"ref_fixed_{t}", "fixed threshold (reference row)", float("nan"), "-", t=t)

# ---- COS classes under the top block's control flags ----
inv25 = {i + 1: c for i, c in enumerate(cosd["2025"][3])}
fl = cvalid & (np.abs(np.nan_to_num(control)) > t_cli) & (blk == top)
v, n = np.unique(cosd["2025"][2][fl], return_counts=True); o = np.argsort(n)[::-1][:3]
top_cls = {str(inv25.get(int(v[i]), "none")): round(float(n[i] / n.sum()), 3) for i in o} if n.size else {}

# ---- sweep ----
sweep = []
for b, a in SWEEP:
    dw, d, nwp = pair(b, a)
    p, pw = p99(d), p99(dw)
    lb = np.array([float(np.percentile(np.abs(d[np.isfinite(d) & (blk != k)]), 99)) for k in range(nb)])
    gap = (np.datetime64(f"{a.split('_')[2][:4]}-{a.split('_')[2][4:6]}-{a.split('_')[2][6:]}")
           - np.datetime64(f"{b.split('_')[2][:4]}-{b.split('_')[2][4:6]}-{b.split('_')[2][6:]}")).astype(int)
    sweep.append({"pair": f"{b}->{a}", "gap_days": int(gap), "p99_water_excluded": round(p, 4),
                  "threshold_water_excluded": snap(p), "p99_with_water": round(pw, 4), "threshold_with_water": snap(pw),
                  "water_px_dropped": nwp, "lobo_p99_min": round(float(lb.min()), 4), "lobo_p99_max": round(float(lb.max()), 4),
                  "lobo_thresholds": json.dumps({str(v): int(c) for v, c in zip(*np.unique([snap(x) for x in lb], return_counts=True))})})

# ---- T06-style block bootstrap of areas ----
def area_boot(t, reps=2000, seed=1):
    inc, dec = flags(t)
    ninc = np.bincount(blk.ravel(), weights=inc.ravel(), minlength=nb)
    ndec = np.bincount(blk.ravel(), weights=dec.ravel(), minlength=nb)
    npx = np.bincount(blk.ravel(), minlength=nb)
    idx = np.random.default_rng(seed).integers(0, nb, size=(reps, nb))
    out = {}
    for name, cnt in (("increase_ha", ninc), ("decrease_ha", ndec)):
        s = cnt[idx].sum(1) / 100
        ratio = cnt[idx].sum(1) / npx[idx].sum(1) * npx.sum() / 100
        # pixel bootstrap: binomial over all grid pixels (same as resampling pixels with replacement)
        pix = np.random.default_rng(seed).binomial(npx.sum(), cnt.sum() / npx.sum(), size=reps) / 100
        out[name] = {"point": round(cnt.sum() / 100, 2),
                     "block_p2.5": round(float(np.percentile(s, 2.5)), 1), "block_p50": round(float(np.median(s)), 1),
                     "block_p97.5": round(float(np.percentile(s, 97.5)), 1),
                     "block_width": round(float(np.percentile(s, 97.5) - np.percentile(s, 2.5)), 1),
                     "ratio_p2.5": round(float(np.percentile(ratio, 2.5)), 1), "ratio_p97.5": round(float(np.percentile(ratio, 97.5)), 1),
                     "pixel_p2.5": round(float(np.percentile(pix, 2.5)), 1), "pixel_p97.5": round(float(np.percentile(pix, 97.5)), 1),
                     "top_block_share_of_area": round(float(cnt.max() / max(cnt.sum(), 1)), 3)}
    return out
areas = {str(t_cli): area_boot(t_cli)}
for t in (0.15, 0.30):
    if str(t) not in areas:
        areas[str(t)] = area_boot(t)

cols = []
for r in rows:
    for k in r:
        if k not in cols:
            cols.append(k)
with open(OUT / f"T33_{CASE}_threshold_rules.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)
with open(OUT / f"T33_{CASE}_control_pair_sweep.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(sweep[0])); w.writeheader(); w.writerows(sweep)
log = {"case": CASE, "run_id": res["run_id"], "threshold_cli": t_cli, "threshold_rule_cli": rule_cli,
       "control_water_px_dropped": ctrl_water_px, "blocks": nb, "block_cols": ncol, "grid": GRID,
       "cos_check": {"f1_here": score(t_cli)["cos_f1"], "f1_reference_cos_json": pub_f1},
       "rules": rows, "sweep": sweep,
       "lobo": {"p99_min": round(float(lobo.min()), 4), "p99_max": round(float(lobo.max()), 4), "argmin_block": bmin,
                "argmin_row_col": [bmin // ncol, bmin % ncol], "folds_by_threshold": lobo_counts, "blocks_that_move_threshold": moved},
       "top_control_block": {"block": top, "row_col": [top // ncol, top % ncol],
                             "share_of_control_flags": round(float(n_flag[top] / max(n_flag.sum(), 1)), 3),
                             "cos2025_classes_under_its_flags": top_cls},
       "p99_after_dropping_top_k_blocks": drop_curve, "block_bootstrap_p99": bb,
       "second_pair_water_px_dropped": nw2,
       "area_bootstrap": {"method": "1 km blocks with replacement, as many as there are, 2,000 reps, seed 1 (numpy default_rng)", "by_threshold": areas},
       "python": platform.python_version(), "numpy": np.__version__, "runtime_s": round(time.time() - T0, 1)}
(OUT / f"T33_{CASE}_run.json").write_text(json.dumps(log, indent=1, default=float))
print(json.dumps({k: log[k] for k in ("case", "threshold_cli", "cos_check", "lobo", "top_control_block", "block_bootstrap_p99", "area_bootstrap", "runtime_s")}, indent=1, default=float))
for r in rows:
    print(r["rule"], r["p99_abs_delta"], r["threshold"], r["increase_ha"], r["decrease_ha"], r["cos_f1"], r["cos_polygon_f1"])
for s in sweep:
    print(s)
