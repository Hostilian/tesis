"""T44 step 3: figures. Usage: python -I t44_figures.py <data_dir> <out_dir>
fig 1: centred BSI delta distributions (COS mining on SCL water, COS mining on land, outside mining), both mines.
fig 2: DGT orthophotos 2018 / 2025 (ogcapi.dgterritorio.gov.pt ortos2018-rgb / ortos2025-rgb, CC BY 4.0) of the
       COS mining extent, next to the centred delta with COS 2025 mining outline and the run threshold."""
import io, json, sys, time, urllib.request
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from pyproj import Transformer

d_dir, o_dir = Path(sys.argv[1]), Path(sys.argv[2])
CASES = {"neves_corvo_mine": ("Neves-Corvo", 0.05), "aljustrel_mine": ("Aljustrel", 0.075)}
C = {"water": "#257de0", "land": "#f47230", "out": "#00b894"}
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})

fig, axs = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
bins = np.linspace(-0.3, 0.3, 121)
for ax, (case, (name, t)) in zip(axs, CASES.items()):
    a = np.load(d_dir / f"{case}.npz"); dd = np.load(d_dir / f"{case}_derived.npz")
    v, m, cen = dd["valid"], dd["mine25"], dd["cen"]
    w = (a["scl_before"] == 6) & (a["scl_after"] == 6)
    groups = [("COS mining, SCL water both dates", m & v & w, C["water"]),
              ("COS mining, land", m & v & ~w, C["land"]),
              ("outside COS mining", ~m & ~dd["mine18"] & v, C["out"])]
    for lab, s, col in groups:
        h, e = np.histogram(cen[s], bins=bins, density=True)
        ax.step(e[:-1], h, where="post", color=col, lw=2, label=f"{lab} ({s.sum()/100:.0f} ha)")
    for x, ls in ((0.05, ":"), (0.075, "--")):
        ax.axvline(x, color="#555", lw=1, ls=ls)
    ax.text(t + 0.005, ax.get_ylim()[1] * 0.92 if ax.get_ylim()[1] else 1, f"run threshold {t}", color="#333", fontsize=8)
    ax.set_title(f"{name}: centred BSI change 2018-2025", loc="left", fontsize=10)
    ax.set_xlabel("centred delta BSI (after minus before, scene median removed)")
    ax.grid(axis="y", color="#e5e5e5", lw=0.6); ax.legend(frameon=False, fontsize=7.5, loc="upper left")
axs[0].set_ylabel("density")
fig.text(0.01, 0.005, "Dotted line 0.05 (Neves threshold), dashed 0.075 (Aljustrel threshold). Sentinel-2 L2A, Earth Search; COS 2025v1 (DGT).", fontsize=7, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(o_dir / "T44_fig_delta_distributions.png", dpi=150); plt.close(fig)

OGC = ("https://ogcapi.dgterritorio.gov.pt/collections/{c}/map?f=png&crs=http://www.opengis.net/def/crs/EPSG/0/3857"
       "&bbox-crs=http://www.opengis.net/def/crs/EPSG/0/3857&bbox={b}&width={w}&height={h}")
def ortho(coll, b3857, w, h):
    url = OGC.format(c=coll, b=",".join(f"{x:.2f}" for x in b3857), w=w, h=h)
    for k in range(4):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return Image.open(io.BytesIO(r.read())).convert("RGB"), url
        except Exception as e:  # noqa: BLE001
            err = e; time.sleep(3 * (k + 1))
    raise RuntimeError(f"{url} {err}")

urls = {}
fig, axs = plt.subplots(2, 3, figsize=(13, 8.4))
for row, (case, (name, t)) in zip(axs, CASES.items()):
    meta = json.loads((d_dir / f"{case}.json").read_text()); g = meta["grid"]
    dd = np.load(d_dir / f"{case}_derived.npz"); m = dd["mine25"]
    ys, xs = np.nonzero(m); pad = 25
    r0, r1 = max(ys.min() - pad, 0), min(ys.max() + pad, m.shape[0]); c0, c1 = max(xs.min() - pad, 0), min(xs.max() + pad, m.shape[1])
    x0 = g["transform"][2] + c0 * 10; x1 = g["transform"][2] + c1 * 10
    y1 = g["transform"][5] - r0 * 10; y0 = g["transform"][5] - r1 * 10
    tr = Transformer.from_crs(g["crs"], "EPSG:3857", always_xy=True)
    X, Y = tr.transform([x0, x1, x0, x1], [y0, y0, y1, y1])
    b = (min(X), min(Y), max(X), max(Y)); asp = (b[3] - b[1]) / (b[2] - b[0])
    W = 1400; H = int(W * asp)
    for ax, yr in zip(row[:2], ("2018", "2025")):
        im, u = ortho(f"ortos{yr}-rgb", b, W, H); urls[f"{case}_{yr}"] = u
        ax.imshow(im, extent=(x0, x1, y0, y1))
        ax.contour(np.arange(c0, c1) * 10 + g["transform"][2] + 5, g["transform"][5] - np.arange(r0, r1) * 10 - 5,
                   m[r0:r1, c0:c1].astype(float), levels=[0.5], colors="yellow", linewidths=0.8)
        ax.set_title(f"{name}: DGT orthophoto {yr}", loc="left", fontsize=10); ax.set_xticks([]); ax.set_yticks([])
    cen = np.where(dd["valid"], dd["cen"], np.nan)[r0:r1, c0:c1]
    ax = row[2]
    imh = ax.imshow(cen, cmap="RdBu_r", vmin=-0.15, vmax=0.15, extent=(x0, x1, y0, y1), interpolation="nearest")
    ax.contour(np.arange(c0, c1) * 10 + g["transform"][2] + 5, g["transform"][5] - np.arange(r0, r1) * 10 - 5,
               m[r0:r1, c0:c1].astype(float), levels=[0.5], colors="black", linewidths=0.8)
    ax.contour(np.arange(c0, c1) * 10 + g["transform"][2] + 5, g["transform"][5] - np.arange(r0, r1) * 10 - 5,
               (np.nan_to_num(cen) > t).astype(float), levels=[0.5], colors="#00a888", linewidths=0.5)
    ax.set_title(f"{name}: centred delta BSI (green line > {t})", loc="left", fontsize=10); ax.set_xticks([]); ax.set_yticks([])
    fig.colorbar(imh, ax=ax, fraction=0.035, pad=0.02, label="centred delta BSI; grey/blank = invalid")
fig.text(0.01, 0.005, "Outline: COS 2025v1 mining (1.6.x). Orthophotos: DGT ortos2018-rgb / ortos2025-rgb via ogcapi.dgterritorio.gov.pt, CC BY 4.0. Same extent per row.", fontsize=7, color="#555")
fig.tight_layout(rect=(0, 0.02, 1, 1)); fig.savefig(o_dir / "T44_fig_mines_ortho_delta.png", dpi=130); plt.close(fig)
(o_dir / "T44_fig_ortho_urls.json").write_text(json.dumps(urls, indent=1))
print("ok")
