"""T46 step 2: irrigation water demand of the mapped 2018->2025 orchard expansion.

Inputs (written by fetch_climate.py and t46_areas.py):
  data/T46_daily_<case>.csv   NASA POWER daily weather (MERRA-2, SYN1deg, IMERG)
  data/T46_<case>_blocks.csv  per-1-km-block pixel counts by flag x COS class x type
Outputs: data/T46_et0_annual.csv, data/T46_rates.csv, data/T46_water.json, data/T46_bootstrap_draws.csv.gz

Every assumption is tagged A-01 ... in ASSUMPTIONS and in T46_result.md.
Usage: python -I t46_water.py <datadir>
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

D = Path(sys.argv[1])
CASES = ["alqueva_olive", "alentejo_box2"]
YEARS = list(range(2018, 2026))
N_REP, SEED = 2000, 1
MASK = os.environ.get("T46_MASK", "")   # "" = published flags; "_P2" = T39 persistence rule

ASSUMPTIONS = {
    "A-01": "Reference ET0 = FAO-56 Penman-Monteith (eq. 6), daily, from NASA POWER MERRA-2 Tmax/Tmin/Tdew/WS2M and SYN1deg all-sky shortwave; grid cells, not station data.",
    "A-01b": "MERRA-2 Tmax is bias-corrected by subtracting the 2018-2024 mean difference to the Beja GSOD station (1.84 C, t46_station_check.py). Without it ET0 is ~10 % higher (station-input ET0 / MERRA-2 ET0 = 0.907).",
    "A-02": "Site elevation 150 m for air pressure (both boxes lie at ~100-200 m); albedo 0.23; G = 0 at daily step.",
    "A-03": "Rainfall = IMERG daily total (NASA POWER copy). Days with P < 0.2 ET0 are treated as fully intercepted/evaporated (FAO-56 ch. 8 guidance). No runoff.",
    "A-04": "Olive Kc from FAO-56 Table 12 (40-60 % ground cover): ini 0.65, mid 0.70, end 0.70; stages 30/90/60/90 d from 1 March (Table 11, Mediterranean). Outside the 270-day season Kc = 0.65 (evergreen). Same curve for hedgerow and canopy olives.",
    "A-05": "Almond Kc from FAO-56 Table 12 (no ground cover): ini 0.40, mid 0.90, end 0.65; stages 20/70/120/60 d from 1 March (Table 11 row as recalled; the row was not re-read from the FAO page). After leaf fall Kc = 0.20 (Table 12 footnote 18).",
    "A-06": "Kc mid and Kc end adjusted for climate with FAO-56 eq. 62/65 form [0.04(u2-2) - 0.004(RHmin-45)](h/3)^0.3, h = 4 m olive, 5 m almond, RHmin from Tdew and Tmax, means over each stage.",
    "A-07": "Root-zone balance (FAO-56 eq. 85), no water stress: TAW = 140 mm/m x Zr; Zr olive 1.2 m, almond 1.0 m (lower ends of Table 22 because drip wets a limited volume); p olive 0.65, almond 0.40 (Table 22). Irrigate back to field capacity when depletion > RAW. Spin-up from 1 Jan 2015 at field capacity.",
    "A-08": "Gross = net / application efficiency. Drip efficiency drawn uniform 0.85-0.95 in the bootstrap; 0.90 for point values.",
    "A-09": "COS 'Pomares' (2.2.2.x) are treated as almond. COS does not name the species; almond is the main orchard crop planted in the Alqueva irrigation area 2018-2025 (EDIA reports olive and almond as the two dominant crops). If some are other fruit, the almond rate is roughly right for peach/plum but too high for pistachio.",
    "A-10": "EDIA scenario uses the PAUA 2025 reference allocations (dotacoes) per crop, m3/ha/yr, adult trees, normal year: olive hedgerow 3,700, olive canopy 3,100, traditional olive 1,400, almond 6,400; dry year: 4,400 / 3,800 / 1,600 / 7,000; young trees: 1,800 / 1,500 / 700 / 2,500. These are caps on supply at the hydrant, not measured use. COS 'Olival em copa de baixa densidade' -> traditional; 'alta densidade' -> canopy; 'sebe' -> hedgerow.",
    "A-11": "Aug-2018 NDVI >= 0.50 is read as a green summer (irrigated) crop before planting, i.e. land that already used irrigation water.",
    "A-16": "Net demand on detected new orchard that was a green (irrigated) summer crop in Aug 2018 = orchard EDIA allocation minus the prior crop's EDIA allocation (PAUA 2025 Annex I): sunflower 4,900 m3/ha (low prior use, upper net) to maize 8,200 m3/ha (high prior use, lower net). The prior crop is not known.",
    "A-12": "Area uncertainty = 1 km block bootstrap of the published increase mask (T06/T33 method, 2,000 replicates, seed 1, sum form). It covers spatial sampling over the box, not classification error; T06 shows it is a lower bound.",
    "A-13": "Vineyards (<= 4 ha per box) are left out; areas with no COS polygon get no water.",
    "A-14": "'Maturation' term: increase pixels over orchards already mapped by COS in 2018 are assumed to have been young trees in 2018 that are adult by 2025; their extra demand = adult minus young rate (EDIA ratio applied to FAO too). This is an upper bound: some of these flags are canopy or inter-row greening, not new demand.",
    "A-15": "2025-state (Alqueva only): pixels whose NDVI first crossed +0.30 in 2022-2025 (T20 annual series) count as young trees in 2025.",
}

# ---------------------------------------------------------------- ET0 (FAO-56)
def et0_pm(df, lat_deg, z=150.0):
    tmax, tmin, tdew, u2 = df.T2M_MAX, df.T2M_MIN, df.T2MDEW, df.WS2M
    rs = df.ALLSKY_SFC_SW_DWN * 0.0864                         # W m-2 -> MJ m-2 d-1
    tmean = (tmax + tmin) / 2
    P = 101.3 * ((293 - 0.0065 * z) / 293) ** 5.26
    gamma = 0.000665 * P
    es_ = lambda t: 0.6108 * np.exp(17.27 * t / (t + 237.3))
    es = (es_(tmax) + es_(tmin)) / 2
    ea = es_(tdew)
    delta = 4098 * es_(tmean) / (tmean + 237.3) ** 2
    J = df.index.dayofyear.values
    phi = np.radians(lat_deg)
    dr = 1 + 0.033 * np.cos(2 * np.pi * J / 365)
    dec = 0.409 * np.sin(2 * np.pi * J / 365 - 1.39)
    ws = np.arccos(-np.tan(phi) * np.tan(dec))
    Ra = 24 * 60 / np.pi * 0.0820 * dr * (ws * np.sin(phi) * np.sin(dec) + np.cos(phi) * np.cos(dec) * np.sin(ws))
    Rso = (0.75 + 2e-5 * z) * Ra
    Rns = (1 - 0.23) * rs
    sigma = 4.903e-9
    Rnl = sigma * ((tmax + 273.16) ** 4 + (tmin + 273.16) ** 4) / 2 * (0.34 - 0.14 * np.sqrt(ea)) * (1.35 * np.minimum(rs / Rso, 1.0) - 0.35)
    Rn = Rns - Rnl
    et0 = (0.408 * delta * Rn + gamma * 900 / (tmean + 273) * u2 * (es - ea)) / (delta + gamma * (1 + 0.34 * u2))
    hs = 0.0023 * (tmean + 17.8) * np.sqrt(np.maximum(tmax - tmin, 0)) * 0.408 * Ra   # Hargreaves-Samani check
    rhmin = 100 * ea / es_(tmax)
    return et0.clip(lower=0), hs, rhmin


# ---------------------------------------------------------------- Kc curves
CROPS = {
    "olive": dict(ini=0.65, mid=0.70, end=0.70, stages=(30, 90, 60, 90), off=0.65, h=4.0, zr=1.2, p=0.65),
    "almond": dict(ini=0.40, mid=0.90, end=0.65, stages=(20, 70, 120, 60), off=0.20, h=5.0, zr=1.0, p=0.40),
}
AWC = 140.0  # mm per m
ADJUST_KC = True
_sc = Path(sys.argv[1]) / "T46_station_check.json"
TMAX_BIAS = json.load(open(_sc))["mean_bias_merra2_minus_station"]["T2M_MAX"] if _sc.exists() else 0.0


def adj(k, u2, rhmin, h):
    if not ADJUST_KC:
        return k
    return k + (0.04 * (u2 - 2) - 0.004 * (rhmin - 45)) * (h / 3) ** 0.3


def kc_series(idx, crop, u2, rhmin):
    c = CROPS[crop]
    kc = pd.Series(c["off"], index=idx, dtype=float)
    L1, L2, L3, L4 = c["stages"]
    for y in sorted(set(idx.year)):
        s = pd.Timestamp(f"{y}-03-01")
        e1, e2, e3, e4 = [s + pd.Timedelta(days=d) for d in np.cumsum([L1, L2, L3, L4])]
        mid_win = (idx >= e2) & (idx < e3)
        end_win = (idx >= e3) & (idx < e4)
        kmid = adj(c["mid"], u2[mid_win].mean(), rhmin[mid_win].mean(), c["h"])
        kend = adj(c["end"], u2[end_win].mean(), rhmin[end_win].mean(), c["h"]) if c["end"] > 0.45 else c["end"]
        for d in idx[(idx >= s) & (idx < e4)]:
            t = (d - s).days
            if t < L1:
                k = c["ini"]
            elif t < L1 + L2:
                k = c["ini"] + (kmid - c["ini"]) * (t - L1) / L2
            elif t < L1 + L2 + L3:
                k = kmid
            else:
                k = kmid + (kend - kmid) * (t - L1 - L2 - L3) / L4
            kc[d] = k
    return kc


def water_balance(et0, p, kc, crop):
    c = CROPS[crop]
    taw = AWC * c["zr"]; raw = c["p"] * taw
    pe = p.where(p >= 0.2 * et0, 0.0)
    dr, irr = 0.0, []
    for etc, r in zip((kc * et0).values, pe.values):
        dr = max(dr - r, 0.0) + etc        # rain refills (excess drains), then crop use
        i = 0.0
        if dr > raw:
            i = dr; dr = 0.0
        irr.append(i)
    return pd.Series(irr, index=et0.index)


# ---------------------------------------------------------------- rates
EDIA = {  # A-10, PAUA 2025 Annex I (normal) and Annex V (dry), m3/ha
    "olive_hedgerow": dict(adult=3700, dry=4400, young=1800, fao="olive"),
    "olive_canopy_hd": dict(adult=3100, dry=3800, young=1500, fao="olive"),
    "olive_canopy_ld": dict(adult=1400, dry=1600, young=700, fao="olive"),
    "orchard_hedgerow": dict(adult=6400, dry=7000, young=2500, fao="almond"),
    "orchard_canopy_hd": dict(adult=6400, dry=7000, young=2500, fao="almond"),
    "orchard_canopy_ld": dict(adult=6400, dry=7000, young=2500, fao="almond"),
}
TYPES = list(EDIA)


def main():
    climate, fao_net = {}, {}
    et0_rows = []
    for case in CASES:
        df = pd.read_csv(D / f"T46_daily_{case}.csv", parse_dates=["date"], index_col="date")
        meta = json.load(open(D / "T46_climate_fetch.json"))["boxes"][case]
        df_raw = df.copy()
        df["T2M_MAX"] = df["T2M_MAX"] - TMAX_BIAS
        et0, hs, rhmin = et0_pm(df, meta["centroid"][1])
        et0_raw, _, _ = et0_pm(df_raw, meta["centroid"][1])
        p = df.IMERG_PRECTOT
        for crop in CROPS:
            kc = kc_series(df.index, crop, df.WS2M, rhmin)
            irr = water_balance(et0, p, kc, crop)
            global ADJUST_KC
            ADJUST_KC = False
            irr_noadj = water_balance(et0, p, kc_series(df.index, crop, df.WS2M, rhmin), crop)
            ADJUST_KC = True
            irr_rawet0 = water_balance(et0_raw, p, kc, crop)
            etc = kc * et0
            for y in YEARS:
                m = df.index.year == y
                fao_net[(case, crop, y)] = irr[m].sum() * 10.0          # mm -> m3/ha
                et0_rows.append(dict(case=case, crop=crop, year=y, et0_mm=round(et0[m].sum(), 1),
                                     et0_hargreaves_mm=round(hs[m].sum(), 1), etc_mm=round(etc[m].sum(), 1),
                                     rain_imerg_mm=round(p[m].sum(), 1), rain_merra2_mm=round(df.PRECTOTCORR[m].sum(), 1),
                                     et0_raw_merra2_mm=round(et0_raw[m].sum(), 1),
                                     net_irrigation_mm=round(irr[m].sum(), 1),
                                     net_irrigation_mm_no_kc_adjust=round(irr_noadj[m].sum(), 1),
                                     net_irrigation_mm_raw_merra2_et0=round(irr_rawet0[m].sum(), 1),
                                     kc_mean_jun_sep=round(kc[m & (df.index.month >= 6) & (df.index.month <= 9)].mean(), 3),
                                     gross_m3_ha_eff090=round(irr[m].sum() * 10 / 0.90)))
    et0_df = pd.DataFrame(et0_rows)
    et0_df.to_csv(D / "T46_et0_annual.csv", index=False)

    # rate table (point values)
    rate_rows = []
    for case in CASES:
        for t in TYPES:
            e = EDIA[t]
            fy = np.array([fao_net[(case, e["fao"], y)] for y in YEARS]) / 0.90
            rate_rows.append(dict(case=case, type=t, edia_adult=e["adult"], edia_dry=e["dry"], edia_young=e["young"],
                                  fao_gross_mean=round(fy.mean()), fao_gross_min=round(fy.min()), fao_gross_max=round(fy.max())))
    pd.DataFrame(rate_rows).to_csv(D / "T46_rates.csv", index=False)

    rng = np.random.default_rng(SEED)
    out = {"mask": MASK or "published", "assumptions": ASSUMPTIONS, "n_rep": N_REP, "seed": SEED, "years_weather": YEARS, "cases": {}}
    draws_all = []
    for case in CASES:
        B = pd.read_csv(D / f"T46_{case}{MASK}_blocks.csv")
        nb = int(B.block.max()) + 1
        B = B[B.type25.isin(TYPES)]
        # components: name -> (row mask, rate kind)
        comps = {
            "mapped_new": (B.inc == 1) & (B.cos_change == "new_perm"),
            "mapped_new_young": (B.inc == 1) & (B.cos_change == "new_perm") & (B.young_first_cross_2022plus == 1),
            "mapped_stable": (B.inc == 1) & (B.cos_change == "stable_perm"),
            "mapped_new_dry2018": (B.inc == 1) & (B.cos_change == "new_perm") & (B.green_aug2018 == 0),
            "mapped_new_green2018": (B.inc == 1) & (B.cos_change == "new_perm") & (B.green_aug2018 == 1),
            "cos_new_all": (B.cos_change == "new_perm"),
            "cos_new_all_green2018": (B.cos_change == "new_perm") & (B.green_aug2018 == 1),
        }
        # area[block, type] for each component (ha)
        A = {}
        for k, m in comps.items():
            a = np.zeros((nb, len(TYPES)))
            g = B[m].groupby(["block", "type25"]).pixels.sum()
            for (bl, t), n in g.items():
                a[bl, TYPES.index(t)] = n / 100.0
            A[k] = a
        edia_ad = np.array([EDIA[t]["adult"] for t in TYPES], float)
        edia_dry = np.array([EDIA[t]["dry"] for t in TYPES], float)
        edia_yg = np.array([EDIA[t]["young"] for t in TYPES], float)
        young_ratio = edia_yg / edia_ad
        fao_by_year = np.array([[fao_net[(case, EDIA[t]["fao"], y)] for t in TYPES] for y in YEARS])  # net m3/ha

        def demand(area_t, kind, fao_net_t=None, eff=0.90):
            if kind == "edia":
                return area_t @ edia_ad
            if kind == "edia_dry":
                return area_t @ edia_dry
            if kind == "fao":
                return area_t @ (fao_net_t / eff)

        def all_q(areas, fao_net_t, eff):
            r = {}
            for kind in ("edia", "edia_dry", "fao"):
                r[f"Q1_mapped_new_{kind}"] = demand(areas["mapped_new"], kind, fao_net_t, eff)
                mat = areas["mapped_stable"] * (1 - young_ratio)
                r[f"Q3_maturation_{kind}"] = demand(mat, kind, fao_net_t, eff)
                r[f"Q4_cos_new_all_{kind}"] = demand(areas["cos_new_all"], kind, fao_net_t, eff)
            for kind in ("edia", "fao"):
                r[f"Q1a_mapped_new_dry2018_{kind}"] = demand(areas["mapped_new_dry2018"], kind, fao_net_t, eff)
                r[f"Q1b_mapped_new_green2018_gross_{kind}"] = demand(areas["mapped_new_green2018"], kind, fao_net_t, eff)
            g = areas["mapped_new_green2018"]
            r["Q1b_mapped_new_green2018_net_edia_prior_sunflower"] = g @ edia_ad - g.sum() * 4900.0
            r["Q1b_mapped_new_green2018_net_edia_prior_maize"] = g @ edia_ad - g.sum() * 8200.0
            # 2025 state (Alqueva): young pixels at young rate
            yg = areas["mapped_new_young"]
            r["Q5_mapped_new_2025state_edia"] = r["Q1_mapped_new_edia"] - yg @ (edia_ad - edia_yg)
            r["Q5_mapped_new_2025state_fao"] = r["Q1_mapped_new_fao"] - yg @ ((fao_net_t / eff) * (1 - young_ratio))
            for k in ("mapped_new", "mapped_stable", "cos_new_all", "cos_new_all_green2018", "mapped_new_young", "mapped_new_dry2018", "mapped_new_green2018"):
                r[f"area_{k}_ha"] = areas[k].sum()
            return r

        point_areas = {k: v.sum(0) for k, v in A.items()}
        fao_mean = fao_by_year.mean(0)
        point = all_q(point_areas, fao_mean, 0.90)
        # bootstrap: blocks with replacement (T06 sum form), weather year and efficiency drawn per replicate
        draws = []
        for r in range(N_REP):
            idx = rng.integers(0, nb, nb)
            yi = rng.integers(0, len(YEARS))
            eff = rng.uniform(0.85, 0.95)
            areas = {k: v[idx].sum(0) for k, v in A.items()}
            q = all_q(areas, fao_by_year[yi], eff)
            q.update(rep=r, weather_year=YEARS[yi], eff=eff)
            draws.append(q)
        dd = pd.DataFrame(draws); dd.insert(0, "case", case)
        draws_all.append(dd)
        res = {}
        for k, v in point.items():
            col = dd[k]
            scale = 1.0 if k.startswith("area_") else 1e-6     # m3 -> hm3
            res[k] = dict(point=round(v * scale, 4 if scale < 1 else 2),
                          p2_5=round(col.quantile(0.025) * scale, 4 if scale < 1 else 2),
                          p50=round(col.quantile(0.5) * scale, 4 if scale < 1 else 2),
                          p97_5=round(col.quantile(0.975) * scale, 4 if scale < 1 else 2))
        res["fao_gross_m3_ha_by_year_eff090"] = {str(y): {t: round(fao_by_year[i, j] / 0.9) for j, t in enumerate(TYPES)} for i, y in enumerate(YEARS)}
        res["weighted_rate_m3_ha"] = {
            "mapped_new_edia": round(point["Q1_mapped_new_edia"] / point["area_mapped_new_ha"]),
            "mapped_new_fao": round(point["Q1_mapped_new_fao"] / point["area_mapped_new_ha"]),
            "cos_new_all_edia": round(point["Q4_cos_new_all_edia"] / point["area_cos_new_all_ha"]),
            "cos_new_all_fao": round(point["Q4_cos_new_all_fao"] / point["area_cos_new_all_ha"]),
        }
        out["cases"][case] = res
    pd.concat(draws_all).to_csv(D / f"T46_bootstrap_draws{MASK}.csv.gz", index=False, float_format="%.1f")
    json.dump(out, open(D / f"T46_water{MASK}.json", "w"), indent=1)
    print(et0_df.groupby(["case", "crop"])[["et0_mm", "et0_hargreaves_mm", "etc_mm", "rain_imerg_mm", "net_irrigation_mm", "gross_m3_ha_eff090"]].mean().round(0))
    print(et0_df[et0_df.crop == "olive"][["case", "year", "et0_mm", "et0_hargreaves_mm", "rain_imerg_mm", "net_irrigation_mm"]].to_string())
    print(et0_df[et0_df.crop == "almond"][["case", "year", "net_irrigation_mm"]].T.to_string())
    for case in CASES:
        print(case)
        for k, v in out["cases"][case].items():
            if k.startswith(("Q", "area", "weighted")):
                print(" ", k, v)


if __name__ == "__main__":
    main()
