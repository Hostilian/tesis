"""T26: control-pair threshold robustness for neves_corvo_mine (repeat of T15 for Alqueva).

Rules (same set as T15, fixed before looking at areas or COS scores):
  R0  published      : smallest config-grid value >= p99(|control delta|), control centred by its own median
  R1  LOBO           : same rule with one 1 km block left out (median re-computed per fold);
                       a = median of fold p99s, b = lowest fold p99, c = highest fold p99
  R2  trim           : b = drop blocks whose own p99 > Q3 + 3*IQR of block p99s; c = drop top 5 % of blocks by flags
  R3  block median   : median over blocks (>= 5000 valid px) of each block's own p99
  R7  water excluded : p99 over control pixels that are not SCL water on either control date
  R10 block bootstrap: median of the p99 over 2000 block resamples (seed 1), re-centring each replicate
  C   median centring: C1 control not centred (main still centred); C2 neither main nor control centred
Supplementary sweep: every orbit-037, cloud < 1 %, baseline 05.xx pair ending on either main date with a
gap of <= 25 days, plus the robustness second-pair control (2025-08-03 -> 08-26, published).
Snap grid = config grid (0.03, 0.05, 0.075, 0.1, 0.15, 0.2), exactly as cs.resolve_threshold.
The fine 0.01 grid used by run_robustness.py is reported as a second column.
Scoring as robustness.reference_definition('bsi'): increase flags in patches >= 1 ha against COS2025
mines and quarries (1.6.x) inside valid & covered-by-both-COS pixels. No water exclusion (as published).
"""
import json, sys, time, csv, platform, re
from pathlib import Path
import numpy as np
sys.path[:0] = ["/tmp/w/scripts", "/tmp/w/repo"]
import s3_catalog as S
from pipeline.src import case_study as cs
from pipeline.src import reference_cos as rc
from pipeline.src import robustness as rb
from affine import Affine
from rasterio.crs import CRS

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
REPO = Path("/tmp/w/repo"); PUB = REPO / "docs/case-study/data/neves_corvo_mine"
CACHE = Path("/tmp/w/cache"); CACHE.mkdir(exist_ok=True)
T0 = time.time()
cfg = cs.CaseStudyConfig.from_file(REPO / "pipeline/case_studies/neves_corvo_mine.json")
res = json.loads((PUB / "results.json").read_text())
rob = json.loads((PUB / "robustness.json").read_text())
man = json.loads((PUB / "manifest.json").read_text())
meta = {m["id"]: m for m in man["inputs"]}
g = res["aoi"]["grid"]
grid_pub = cs.Grid(CRS.from_string(g["crs"]), Affine(*g["transform"]), g["width"], g["height"], tuple(g["bounds"]))
grid = cs.reference_grid(meta[cfg.before_item], cfg.bbox)
assert grid.as_dict() == grid_pub.as_dict()
GRID = sorted(cfg.thresholds)
FINE = rb.grid_values(0.01, 0.20, 0.01)

cache_f = CACHE / "neves_obs.npz"
store = dict(np.load(cache_f)) if cache_f.exists() else {}
def obs(iid):
    if f"{iid}|idx" not in store:
        m = meta[iid] if iid in meta else cs.item_metadata(S.get_item(iid))
        o = cs.load_observation(m, grid, cfg.index, cfg.valid_scl)
        store[f"{iid}|idx"], store[f"{iid}|valid"], store[f"{iid}|scl"] = o.index, o.valid, o.scl
        np.savez(cache_f, **store)
    return store[f"{iid}|idx"], store[f"{iid}|valid"], store[f"{iid}|scl"]
def pair_raw(b, a):
    ib, vb, sb = obs(b); ia, va, sa = obs(a)
    d, j = cs.difference(ib, ia, vb, va)
    return d, j, (sb == 6) | (sa == 6)

def snap(p, grid=GRID):
    for t in grid:
        if t >= p: return float(t)
    return float("nan")
def centred(d):
    return d - np.float32(np.nanmedian(d))
def p99abs(d, sel=None):
    ok = np.isfinite(d) if sel is None else (np.isfinite(d) & sel)
    return float(np.percentile(np.abs(d[ok]), 99))
def p99_recentred(raw, sel):
    v = raw[sel & np.isfinite(raw)]
    v = v - np.float32(np.median(v))
    return float(np.percentile(np.abs(v), 99))

# ---- main pair, published pipeline order ----
draw, joint, water_main = pair_raw(cfg.before_item, cfg.after_item)
craw, cjoint, cwater = pair_raw(cfg.control_before_item, cfg.control_after_item)
main_median = float(np.nanmedian(draw)); ctrl_median = float(np.nanmedian(craw))
delta = draw - np.float32(main_median)
control = craw - np.float32(ctrl_median)
t_pub, rule_pub = cs.resolve_threshold(cfg.primary_threshold, cfg.thresholds, control)
min_px = max(1, int(np.ceil(cfg.min_patch_ha * 10_000 / grid.pixel_size ** 2)))
valid = np.isfinite(delta)

# ---- COS (repo's saved clipped geojsons; DGT API not needed) ----
layers = {}
for year, (coll, prefix) in rc.COLLECTIONS.items():
    feats = json.loads((PUB / f"reference_{coll}.geojson").read_text())["features"]
    raster, codes = rc.rasterize_classes(feats, prefix, grid)
    layers[year] = (raster, codes)
r18, c18 = layers["2018"]; r25, c25 = layers["2025"]
mine25 = rc.code_mask(r25, c25, lambda c: c.startswith(rc.MINING_PREFIXES))
dom = valid & (r18 > 0) & (r25 > 0)

def score(d, t):
    inc = rb.change_mask(d, t, min_px, None, "increase")
    dec = rb.change_mask(d, t, min_px, None, "decrease")
    c = rb.confusion(inc, mine25, dom)
    return dict(increase_ha=round(inc.sum() / 100, 2), decrease_ha=round(dec.sum() / 100, 2),
                mine_tp_px=c["tp"], mine_precision=c["precision"], mine_recall=c["recall"], mine_f1=c["f1"]), inc
_sc = {}
def scores_at(t, which="centred"):
    key = (round(float(t), 4), which)
    if key not in _sc:
        _sc[key] = score(delta if which == "centred" else draw, t)[0]
    return _sc[key]

blk = rb.block_index(delta.shape, 100)
nb = int(blk.max()) + 1
ncol = -(-delta.shape[1] // 100)
cvalid = np.isfinite(craw)

def block_profile(d, t):
    f = np.isfinite(d) & (np.abs(np.nan_to_num(d)) > t)
    n = np.bincount(blk[f], minlength=nb)
    return n, (n / n.sum() if n.sum() else n.astype(float))

rows = []
def add(rule, desc, p, pair, t=None, which="centred", extra_cols=None):
    note = ""
    if t is None:
        t = snap(p)
        if not np.isfinite(t):
            t = round(p, 3); note = "p99 above every grid value (rule would raise); scored at unsnapped p99"
    r = {"rule": rule, "description": desc, "control_pair": pair, "p99_abs_delta": round(p, 5),
         "threshold": t, "threshold_fine_grid": snap(p, FINE) if np.isfinite(p) else float("nan"),
         "main_delta": which, "note": note}
    r.update(scores_at(t, which)); r.update(extra_cols or {}); rows.append(r)

pub_pair = f"{cfg.control_before_item}->{cfg.control_after_item}"
p_pub = p99abs(control)
n_pub, sh_pub = block_profile(control, t_pub)
top = int(np.argmax(sh_pub))
add("R0_published", "published control_p99 (control centred by its own median)", p_pub, pub_pair,
    extra_cols={"top_block": top, "top_block_share": round(float(sh_pub[top]), 3)})

# R1 LOBO, median re-computed per fold (that is what the rule would do on the reduced area)
lobo = np.array([p99_recentred(craw, blk != b) for b in range(nb)])
lobo_fixed = np.array([p99abs(control, blk != b) for b in range(nb)])  # median held at full-scene value
lobo_t = np.array([snap(x) for x in lobo])
lobo_counts = {str(v): int(c) for v, c in zip(*np.unique(lobo_t, return_counts=True))}
moved = [int(b) for b in np.where(lobo_t != t_pub)[0]]
add("R1a_LOBO_median", f"median of the {nb} leave-one-block-out p99s", float(np.median(lobo)), pub_pair,
    extra_cols={"folds_by_threshold": json.dumps(lobo_counts)})
bmin, bmax = int(np.argmin(lobo)), int(np.argmax(lobo))
add("R1b_LOBO_min", "lowest leave-one-block-out p99", float(lobo.min()), pub_pair, extra_cols={"top_block": bmin})
add("R1c_LOBO_max", "highest leave-one-block-out p99", float(lobo.max()), pub_pair, extra_cols={"top_block": bmax})

# R2 trims
def pooled_wo(blocks):
    return p99_recentred(craw, ~np.isin(blk, blocks))
npx = np.bincount(blk[cvalid], minlength=nb)
bp_all = np.array([p99_recentred(craw, blk == b) if npx[b] >= 5000 else np.nan for b in range(nb)])
bq1, bq3 = np.nanpercentile(bp_all, [25, 75]); bfence = bq3 + 3 * (bq3 - bq1)
out_b = [int(b) for b in np.where(bp_all > bfence)[0]]
add("R2b_trim_blockp99_fence", f"drop blocks whose own p99 > Q3+3*IQR of block p99s (fence {bfence:.4f})",
    pooled_wo(out_b), pub_pair, extra_cols={"blocks_dropped": " ".join(map(str, out_b))})
k5 = int(np.ceil(0.05 * nb))
topk = [int(b) for b in np.argsort(n_pub)[::-1][:k5]]
add("R2c_trim_top5pct_blocks", f"drop the 5 % of blocks ({k5}) with most control flags", pooled_wo(topk), pub_pair,
    extra_cols={"blocks_dropped": " ".join(map(str, topk))})
drop_curve = {k: round(pooled_wo([int(b) for b in np.argsort(n_pub)[::-1][:k]]), 5) for k in range(0, 11)}
# R3 block median (block p99 with each block's own median removed, so a per-block offset does not count)
bp = bp_all[np.isfinite(bp_all)]
bp_global = np.array([p99abs(control, blk == b) if npx[b] >= 5000 else np.nan for b in range(nb)])
add("R3_block_median", f"median over {bp.size} blocks (>= 5000 px) of each block's p99", float(np.median(bp)), pub_pair,
    extra_cols={"block_p99_p10_p90": f"{np.percentile(bp,10):.4f} {np.percentile(bp,90):.4f}"})
# R7 water excluded (median and p99 over non-water pixels)
add("R7_published_pair_no_water", "published pair, median and p99 over non-water pixels",
    p99_recentred(craw, ~cwater), pub_pair)

# R4-R6, R8-R9: 2018 mirror pair, as in T15 (ends on the main before date, orbit 037, cloud < 1 %,
# baseline 05.xx, start closest to 20 days earlier -> 2018-07-29)
SB, SA = "S2A_29SNB_20180729_1_L2A", cfg.before_item
c2raw, j2, w2 = pair_raw(SB, SA)
c2 = centred(c2raw); p2 = p99abs(c2)
n2, sh2 = block_profile(c2, snap(p2))
top2 = int(np.argmax(sh2))
add("R4_second_pair_2018", "published rule on the 2018 mirror pair (20 days, ends on main before date)", p2, f"{SB}->{SA}",
    extra_cols={"top_block": top2, "top_block_share": round(float(sh2[top2]), 3), "joint_valid_px": int(j2.sum())})
both = np.concatenate([np.abs(control[np.isfinite(control)]), np.abs(c2[np.isfinite(c2)])])
add("R5_both_pairs_pooled", "p99 over both control pairs pooled (each centred by its own median)", float(np.percentile(both, 99)), "both")
add("R6_max_of_pairs", "larger of the two snapped thresholds", max(p_pub, p2), "both")
add("R8_second_pair_no_water", "2018 mirror pair, median and p99 over non-water pixels", p99_recentred(c2raw, ~w2), f"{SB}->{SA}")
nw = lambda raw, w: np.abs((raw - np.float32(np.nanmedian(raw[~w])))[np.isfinite(raw) & ~w])
add("R9_both_pairs_no_water", "both pairs pooled, non-water pixels", float(np.percentile(np.concatenate([nw(craw, cwater), nw(c2raw, w2)]), 99)), "both")
fl_pub = np.isfinite(control) & (np.abs(np.nan_to_num(control)) > t_pub)
fl_2 = np.isfinite(c2) & (np.abs(np.nan_to_num(c2)) > snap(p2))
water_flags = {"published_pair_share_of_flags_on_scl_water": float((fl_pub & cwater).sum() / fl_pub.sum()),
               "published_pair_block38_flags_on_scl_water": float((fl_pub & cwater & (blk == 38)).sum() / max(1, (fl_pub & (blk == 38)).sum())),
               "published_pair_scl_water_px": int((cwater & np.isfinite(control)).sum()),
               "pair2018_share_of_flags_on_scl_water": float((fl_2 & w2).sum() / fl_2.sum()),
               "pair2018_block38_flags_on_scl_water": float((fl_2 & w2 & (blk == 38)).sum() / max(1, (fl_2 & (blk == 38)).sum())),
               "share_of_published_flags_in_mine25": float((fl_pub & mine25).sum() / fl_pub.sum()),
               "share_of_pair2018_flags_in_mine25": float((fl_2 & mine25).sum() / fl_2.sum()),
               "mine25_px": int(mine25.sum()), "aoi_scl_water_share_main": float(water_main.mean())}
bb_2 = None

# R10 block bootstrap with re-centring per replicate (signed histograms, 1e-4 bins)
edges = np.arange(-2.0, 2.0 + 1e-9, 1e-4)
centres = (edges[:-1] + edges[1:]) / 2
def boot_p99(raw, reps=2000, seed=1, recentre=True, identity=False):
    ok = np.isfinite(raw)
    H = np.stack([np.histogram(raw[ok & (blk == b)], bins=edges)[0] for b in range(nb)]).astype(np.int64)
    rng = np.random.default_rng(seed); idx = rng.integers(0, nb, size=(reps, nb))
    if identity: idx = np.arange(nb)[None, :]
    aa = np.arange(0, 1.0, 1e-4)
    out = []
    for r in idx:
        h = H[r].sum(0); cdf = np.concatenate([[0], np.cumsum(h)]); n = cdf[-1]
        m = centres[np.searchsorted(cdf[1:], 0.5 * n)] if recentre else 0.0
        lo = np.clip(np.searchsorted(edges, m - aa), 0, len(edges) - 1)
        hi = np.clip(np.searchsorted(edges, m + aa), 0, len(edges) - 1)
        inside = cdf[hi] - cdf[lo]
        out.append(aa[np.searchsorted(inside, 0.99 * n)])
    out = np.array(out)
    th = [snap(x) for x in out]
    return {"p2.5": float(np.percentile(out, 2.5)), "p50": float(np.median(out)), "p97.5": float(np.percentile(out, 97.5)),
            "replicates_by_threshold": {str(v): int(c) for v, c in zip(*np.unique(th, return_counts=True))},
            "share_above_0.05": float((out > 0.05).mean())}
# sanity: histogram p99 on the full sample vs exact
bb_pub = boot_p99(craw)
add("R10_block_bootstrap_median", f"median of block-bootstrap p99 (95 % {bb_pub['p2.5']:.4f}-{bb_pub['p97.5']:.4f})",
    bb_pub["p50"], pub_pair, extra_cols={"folds_by_threshold": json.dumps(bb_pub["replicates_by_threshold"])})

# C: median centring
p_raw = p99abs(craw)
add("C1_control_not_centred", "control p99 without removing the control median; main still centred", p_raw, pub_pair)
add("C2_nothing_centred", "neither main nor control centred (rule applied to raw deltas)", p_raw, pub_pair, which="raw")
add("C3_main_raw_published_threshold", "main not centred, published threshold kept", float("nan"), pub_pair, t=t_pub, which="raw")
for t in GRID:
    add(f"ref_fixed_{t}", "fixed threshold (reference row, centred main)", float("nan"), "-", t=t)

# COS classes under control flags in the top blocks
inv25 = {i + 1: c for i, c in enumerate(c25)}; inv25[0] = "none"
def cls(d, t, b):
    f = np.isfinite(d) & (np.abs(np.nan_to_num(d)) > t) & (blk == b)
    v, n = np.unique(r25[f], return_counts=True); o = np.argsort(n)[::-1][:3]
    return {str(inv25.get(int(v[i]), int(v[i]))): round(float(n[i] / n.sum()), 3) for i in o}
top3 = [int(b) for b in np.argsort(n_pub)[::-1][:3]]
blocks_info = {int(b): {"row_col": [b // ncol, b % ncol], "share_of_control_flags": round(float(sh_pub[b]), 3),
                        "control_flag_px": int(n_pub[b]), "valid_px": int(npx[b]),
                        "water_share": round(float(cwater[blk == b].mean()), 3),
                        "mine25_share": round(float(mine25[blk == b].mean()), 3),
                        "cos2025_classes_under_flags": cls(control, t_pub, b)} for b in top3}

# ---- sweep over eligible short control pairs ----
def item_info(iid):
    p = S.get_item(iid).properties
    orb = re.search(r"_R(\d{3})_", p["s2:product_uri"]).group(1)
    return orb, float(p["eo:cloud_cover"]), str(p["s2:processing_baseline"])
cands = []
for y, mo in [(2018, 7), (2018, 8), (2025, 7), (2025, 8)]:
    for iid in S.list_month("29/S/NB", y, mo):
        orb, cc, pb = item_info(iid)
        if orb == "037" and cc < 1 and pb.startswith("05."):
            cands.append(iid)
def day(iid):
    s = iid.split("_")[2]; return np.datetime64(f"{s[:4]}-{s[4:6]}-{s[6:]}")
sweep_pairs = []
for end in (cfg.before_item, cfg.after_item):
    for b in cands:
        gap = int((day(end) - day(b)).astype(int))
        if 0 < gap <= 25: sweep_pairs.append((b, end, "eligible"))
sweep_pairs.append(("S2A_29SNB_20250803_1_L2A", "S2B_29SNB_20250826_0_L2A", "robustness second-pair control (published)"))
sweep = []
for b, a, kind in sweep_pairs:
    raw, j, w = pair_raw(b, a)
    d = centred(raw); p = p99abs(d); t = snap(p)
    n, sh = block_profile(d, t if np.isfinite(t) else round(p, 3))
    lb = np.array([p99_recentred(raw, blk != k) for k in range(nb)])
    pw = p99_recentred(raw, ~w); pr = p99abs(raw)
    tt = t if np.isfinite(t) else round(p, 3)
    sc = scores_at(tt)
    sweep.append({"pair": f"{b}->{a}", "kind": kind, "gap_days": int((day(a) - day(b)).astype(int)),
                  "joint_valid_px": int(j.sum()), "control_median": round(float(np.nanmedian(raw)), 5),
                  "p99": round(p, 5), "threshold": t, "threshold_fine_grid": snap(p, FINE),
                  "p99_not_centred": round(pr, 5), "threshold_not_centred": snap(pr),
                  "p99_water_excluded": round(pw, 5), "threshold_water_excluded": snap(pw),
                  "top_block": int(np.argmax(sh)), "top_block_share": round(float(sh.max()), 3),
                  "lobo_p99_min": round(float(lb.min()), 5), "lobo_p99_max": round(float(lb.max()), 5),
                  "lobo_thresholds": json.dumps({str(v): int(c) for v, c in zip(*np.unique([snap(x) for x in lb], return_counts=True))}),
                  "main_increase_ha_at_threshold": sc["increase_ha"], "main_decrease_ha_at_threshold": sc["decrease_ha"],
                  "main_mine_f1_at_threshold": sc["mine_f1"]})

# ---- baseline check against published files ----
inc_pub = scores_at(t_pub)
ca = rob["date_pairs"]["main_pair"]["cos_agreement"]["0.05"]["pixel_level"]
base = {"threshold": t_pub, "rule": rule_pub, "published_rule": res["threshold"]["rule"],
        "increase_ha": inc_pub["increase_ha"], "published_increase_ha": res["change"]["increase_area_ha"],
        "decrease_ha": inc_pub["decrease_ha"], "published_decrease_ha": res["change"]["decrease_area_ha"],
        "mine_tp_px": inc_pub["mine_tp_px"], "published_tp_px": ca["tp"],
        "mine_f1": inc_pub["mine_f1"], "published_f1": ca["f1"],
        "raw_median_delta_main": main_median, "published_raw_median": res["delta_centering"]["raw_median_delta_main"],
        "control_median": ctrl_median,
        "abs_control_p99": p_pub, "published_abs_control_p99": res["index_summary"]["abs_delta_control_p99"],
        "histogram_p99_full_sample_check": boot_p99(craw, identity=True)["p50"]}

cols = []
for r in rows:
    for k in r:
        if k not in cols: cols.append(k)
with open(OUT / "T26_threshold_rules.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)
with open(OUT / "T26_control_pair_sweep.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(sweep[0])); w.writeheader(); w.writerows(sweep)
with open(OUT / "T26_lobo_folds.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["block", "row", "col", "valid_px", "control_flag_px_at_0.05", "water_share",
                                    "fold_p99_recentred", "fold_threshold", "fold_p99_median_fixed", "block_own_p99"])
    for b in range(nb):
        w.writerow([b, b // ncol, b % ncol, int(npx[b]), int(n_pub[b]), round(float(cwater[blk == b].mean()), 4),
                    round(float(lobo[b]), 5), snap(lobo[b]), round(float(lobo_fixed[b]), 5),
                    "" if not np.isfinite(bp_all[b]) else round(float(bp_all[b]), 5)])
log = {"baseline": base, "rules": rows, "sweep": sweep, "eligible_scenes": cands,
       "lobo": {"n_blocks": nb, "p99_min": float(lobo.min()), "p99_max": float(lobo.max()), "argmin_block": bmin,
                "argmax_block": bmax, "folds_by_threshold": lobo_counts, "blocks_that_move_threshold": moved,
                "median_held_fixed": {"p99_min": float(lobo_fixed.min()), "p99_max": float(lobo_fixed.max()),
                                      "folds_by_threshold": {str(v): int(c) for v, c in zip(*np.unique([snap(x) for x in lobo_fixed], return_counts=True))}}},
       "trim": {"blockp99_fence": float(bfence), "blockp99_dropped": out_b, "top5pct_dropped": topk,
                "p99_after_dropping_top_k_blocks": drop_curve},
       "top_blocks": blocks_info, "water_and_mine_under_control_flags": water_flags, "block_bootstrap_p99": bb_pub,
       "block_bootstrap_p99_pair2018": boot_p99(c2raw),
       "block_bootstrap_p99_not_centred": boot_p99(craw, recentre=False),
       "grid": GRID, "fine_grid": FINE, "python": platform.python_version(), "numpy": np.__version__,
       "runtime_s": round(time.time() - T0, 1)}
json.dump(log, open(OUT / "T26_run.json", "w"), indent=1, default=float)
print(json.dumps({k: log[k] for k in ("baseline", "water_and_mine_under_control_flags", "block_bootstrap_p99_pair2018", "lobo", "trim", "top_blocks", "block_bootstrap_p99", "block_bootstrap_p99_not_centred", "runtime_s")}, indent=1, default=float))
