"""T49 step 1: Sentinel-2 L2A features at the Trimpancho soil samples.

Fixed rule (set before looking at any model score):
  * scenes: Sentinel-2 L2A, tile 29SPB, 1 Jul - 31 Aug 2025, eo:cloud_cover < 1 %
    (dry season, little green vegetation, so soil is most visible)
  * per band, per pixel: median over those scenes, SCL classes 4/5/7 kept
    (vegetation, bare soil, unclassified), everything else masked
  * value at a sample = mean of the 3x3 window of 10 m pixels (20 m bands are
    read on their own grid at the sample point, so ~20-60 m footprint)
Output: T49_data/s2_features.csv
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
from pyproj import Transformer
from pystac_client import Client
from rasterio.windows import Window

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "T49_data" / "raw" / "Explorer_9000_mean_geochemistry_in_Trimpancho.csv"
OUT = ROOT / "T49_data" / "s2_features.csv"
BANDS = ["blue", "green", "red", "rededge1", "rededge2", "rededge3", "nir", "nir08", "swir16", "swir22"]
BBOX = [-7.4512, 37.6969, -7.4051, 37.7089]


def load_samples():
    df = pd.read_csv(RAW, sep=";", skiprows=6, decimal=",")
    df = df.dropna(subset=["Lat", "Long"])
    return df


def main():
    df = load_samples()
    cat = Client.open("https://earth-search.aws.element84.com/v1")
    items = list(cat.search(collections=["sentinel-2-l2a"], bbox=BBOX,
                            datetime="2025-07-01/2025-08-31",
                            query={"eo:cloud_cover": {"lt": 1}}).items())
    items = [i for i in items if i.properties.get("grid:code", "MGRS-29SPB") == "MGRS-29SPB"]
    # one item per date (drop duplicate processing baselines)
    seen, keep = set(), []
    for it in sorted(items, key=lambda i: i.id):
        d = it.properties["datetime"][:10]
        if d not in seen:
            seen.add(d)
            keep.append(it)
    items = keep
    print(len(items), "scenes", file=sys.stderr)

    crs = None
    vals = {b: [] for b in BANDS}
    for it in items:
        scl_href = it.assets["scl"].href
        with rasterio.open(scl_href) as src:
            if crs is None:
                crs = src.crs
                tr = Transformer.from_crs("EPSG:4326", crs, always_xy=True)
                xs, ys = tr.transform(df.Long.values, df.Lat.values)
            r, c = rasterio.transform.rowcol(src.transform, xs, ys)
            r0, c0 = min(r) - 2, min(c) - 2
            win = Window(c0, r0, max(c) - c0 + 3, max(r) - r0 + 3)
            scl = src.read(1, window=win)
            sr, sc = np.array(r) - r0, np.array(c) - c0
        ok_scl = np.isin(scl, [4, 5, 7])
        for b in BANDS:
            a = it.assets[b]
            scale = a.extra_fields.get("raster:bands", [{}])[0].get("scale", 1e-4)
            offset = a.extra_fields.get("raster:bands", [{}])[0].get("offset", -0.1)
            # Element84 already subtracted the 1000 DN offset in the pixels when
            # earthsearch:boa_offset_applied is true, but keeps -0.1 in the STAC
            # metadata; the thesis repo uses 0.0 for the same reason.
            if it.properties.get("earthsearch:boa_offset_applied"):
                offset = 0.0
            with rasterio.open(a.href) as src:
                rr, cc = rasterio.transform.rowcol(src.transform, xs, ys)
                rr, cc = np.array(rr), np.array(cc)
                w = Window(cc.min() - 1, rr.min() - 1, cc.max() - cc.min() + 3, rr.max() - rr.min() + 3)
                arr = src.read(1, window=w).astype("float32")
                lr, lc = rr - (rr.min() - 1), cc - (cc.min() - 1)
            arr = np.where(arr == 0, np.nan, arr * scale + offset)
            # 3x3 mean around each sample on the band's own grid
            v = np.array([np.nanmean(arr[i - 1:i + 2, j - 1:j + 2]) for i, j in zip(lr, lc)])
            # mask by SCL at the sample's 20 m pixel
            good = ok_scl[sr, sc]
            v[~good] = np.nan
            vals[b].append(v)
    feat = pd.DataFrame({b: np.nanmedian(np.vstack(vals[b]), axis=0) for b in BANDS})
    eps = 1e-6
    feat["ndvi"] = (feat.nir - feat.red) / (feat.nir + feat.red + eps)
    feat["iron_oxide_r_b"] = feat.red / (feat.blue + eps)          # ferric iron, B4/B2
    feat["ferrous_swir_nir"] = feat.swir22 / (feat.nir08 + eps)     # ferrous iron proxy
    feat["ferric_nir_red"] = feat.nir08 / (feat.red + eps)
    feat["clay_swir"] = feat.swir16 / (feat.swir22 + eps)           # Al-OH / clay, B11/B12
    feat["bsi"] = ((feat.swir16 + feat.red) - (feat.nir + feat.blue)) / ((feat.swir16 + feat.red) + (feat.nir + feat.blue) + eps)
    out = pd.concat([df.reset_index(drop=True), feat], axis=1)
    out["x_utm"], out["y_utm"] = xs, ys
    out.to_csv(OUT, index=False)
    (ROOT / "T49_data" / "s2_scenes.json").write_text(json.dumps([i.id for i in items], indent=1))
    print(out[BANDS].describe().T[["count", "mean"]], file=sys.stderr)


if __name__ == "__main__":
    main()
