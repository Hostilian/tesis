import json, io, sys, numpy as np, requests
from pyproj import Transformer
from PIL import Image
# Window and box 2 grids (EPSG:32629, 10 m), from the frozen T45/T47 outputs
GRIDS = {
  "window": dict(x0=560000.0, y0=4250000.0, w=4978, h=5978),
  "box2":   dict(x0=554080.0, y0=4205740.0, w=1010, h=1008),
}
t = Transformer.from_crs(32629, 3035, always_xy=True)
URL = "https://image.discomap.eea.europa.eu/arcgis/rest/services/Corine/CLC2018_WM/MapServer/export"
def fetch(name):
    g = GRIDS[name]
    xs = np.array([g["x0"], g["x0"] + g["w"] * 10]); ys = np.array([g["y0"] - g["h"] * 10, g["y0"]])
    corners = [t.transform(x, y) for x in xs for y in ys]
    X = [c[0] for c in corners]; Y = [c[1] for c in corners]
    bbox = (min(X), min(Y), max(X), max(Y))
    # 100 m native cells, padded by 1 cell
    w = int(np.ceil((bbox[2]-bbox[0])/100)) + 2; h = int(np.ceil((bbox[3]-bbox[1])/100)) + 2
    bbox = (bbox[0]-100, bbox[1]-100, bbox[0]-100 + w*100, bbox[1]-100 + h*100)
    p = dict(bbox=",".join(map(str,bbox)), bboxSR=3035, imageSR=3035, size=f"{w},{h}",
             format="png32", transparent="false", layers="show:1", f="image", dpi=96)
    r = requests.get(URL, params=p, timeout=300)
    r.raise_for_status()
    img = np.array(Image.open(io.BytesIO(r.content)).convert("RGBA"))
    return dict(bbox=bbox, w=w, h=h, rgba=img)
if __name__ == "__main__":
    name = sys.argv[1]
    d = fetch(name)
    np.savez_compressed(f"/home/user/t55/clc_export_{name}.npz", rgba=d["rgba"], bbox=np.array(d["bbox"]))
    cols, cnt = np.unique(d["rgba"].reshape(-1,4), axis=0, return_counts=True)
    print(name, d["rgba"].shape, "distinct RGBA:", len(cols))
    print(sorted(zip(cnt.tolist(), [tuple(c) for c in cols.tolist()]), reverse=True)[:25])
