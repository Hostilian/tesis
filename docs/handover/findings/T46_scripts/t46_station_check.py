"""T46 cross-check: NOAA GSOD Beja station (WMO 08562 / 08561, s3://noaa-gsod-pds) vs NASA POWER
MERRA-2 for 2018-2024, and FAO-56 ET0 from station T/Tdew/wind with the same SYN1deg radiation.
GSOD rainfall is incomplete (station 08562 reports ~0 mm in 2023-24), so it is not used.
Usage: python -I t46_station_check.py <datadir>   (expects <datadir>/gsod/YYYY_STATION.csv)"""
import sys, glob, json, importlib.util
from pathlib import Path
import numpy as np, pandas as pd
D = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("w", Path(__file__).with_name("t46_water.py"))
sys_argv = sys.argv; sys.argv = [sys.argv[0], str(D)]
w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w); sys.argv = sys_argv
st = {}
for s in ["08561099999", "08562099999"]:
    df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(str(D / f"gsod/*_{s}.csv")))])
    df.index = pd.to_datetime(df.DATE)
    f2c = lambda x: (x.where(x < 999) - 32) / 1.8
    st[s] = pd.DataFrame({"T2M_MAX": f2c(df.MAX), "T2M_MIN": f2c(df.MIN), "T2MDEW": f2c(df.DEWP),
                          "WS2M": df.WDSP.where(df.WDSP < 999) * 0.5144 * 4.87 / np.log(67.8 * 10 - 5.42)})
stn = st["08561099999"].combine_first(st["08562099999"])
m2 = pd.read_csv(D / "T46_daily_alqueva_olive.csv", parse_dates=["date"], index_col="date").loc["2018":"2024"]
j = stn.join(m2[["ALLSKY_SFC_SW_DWN"]], how="inner").dropna()
mm = m2.loc[j.index]
et_st, _, _ = w.et0_pm(j, 38.07, z=200)
et_m2, _, _ = w.et0_pm(mm, 37.952)
out = {"days": int(len(j)),
       "mean_bias_merra2_minus_station": {k: round(float((mm[k] - j[k]).mean()), 2) for k in ["T2M_MAX", "T2M_MIN", "T2MDEW", "WS2M"]},
       "station_wind_note": "GSOD WDSP (knots, 10 m assumed) scaled to 2 m with FAO-56 eq. 47",
       "et0_annual_mm_station_inputs": {str(y): round(float(v), 0) for y, v in et_st.groupby(et_st.index.year).sum().items()},
       "et0_annual_mm_merra2_same_days": {str(y): round(float(v), 0) for y, v in et_m2.groupby(et_m2.index.year).sum().items()},
       "days_per_year": {str(y): int(v) for y, v in et_st.groupby(et_st.index.year).size().items()},
       "ratio_station_to_merra2": round(float(et_st.sum() / et_m2.sum()), 3)}
json.dump(out, open(D / "T46_station_check.json", "w"), indent=1)
print(json.dumps(out, indent=1))
