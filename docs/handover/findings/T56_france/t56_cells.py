# T56 step 1-3: per-cell RPG aggregates (2018 and 2024), pre-registered in T56_rule.md.
# Cells: 0.10 x 0.08 deg grid, centre inside an approximate Occitanie + PACA box.
import csv, json, sys, time, urllib.request, urllib.parse
from shapely.geometry import box, shape
from shapely.ops import transform
from shapely.validation import make_valid
import pyproj

OUT = '/mnt/project-files/sentinel-handover/T56_france/T56_cells.csv'
ORCH = {'VRG','AGR','NOX','CBT','PRU','PVT','PWT'}
PERM = ORCH | {'OLI','VRC'}
WFS = 'https://data.geopf.fr/wfs/ows'
to2154 = pyproj.Transformer.from_crs(4326, 2154, always_xy=True).transform
to4326 = pyproj.Transformer.from_crs(2154, 4326, always_xy=True).transform

def cells():
    # approximate Occitanie + PACA box (lon, lat)
    lon0, lon1, lat0, lat1 = -0.40, 7.75, 42.35, 45.10
    i = 0
    x = lon0
    while x < lon1:
        y = lat0
        while y < lat1:
            cx, cy = x + 0.05, y + 0.04
            yield i, x, y, x + 0.10, y + 0.08, cx, cy
            i += 1
            y += 0.08
        x += 0.10

def fetch_cell(year, x0, y0, x1, y1):
    # bbox in EPSG:2154 (metres), paged
    a = to2154(x0, y0); b = to2154(x1, y1)
    bbox = f"{min(a[0],b[0])},{min(a[1],b[1])},{max(a[0],b[0])},{max(a[1],b[1])},EPSG:2154"
    feats, start = [], 0
    while True:
        q = urllib.parse.urlencode({'SERVICE':'WFS','VERSION':'2.0.0','REQUEST':'GetFeature',
            'TYPENAMES':f'RPG.{year}:parcelles_graphiques','OUTPUTFORMAT':'application/json',
            'SRSNAME':'EPSG:2154','BBOX':bbox,'COUNT':5000,'STARTINDEX':start})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(WFS + '?' + q, timeout=120) as r:
                    d = json.loads(r.read().decode())
                break
            except Exception:
                time.sleep(5 * (attempt + 1))
        else:
            raise RuntimeError(f'WFS failed {year} {bbox} start {start}')
        feats += d['features']
        if len(d['features']) < 5000:
            break
        start += 5000
    return feats

def aggregate(feats, cell2154):
    ag = 0.0; perm = 0.0; codes = {}
    for f in feats:
        g = shape(f['geometry'])
        if not g.is_valid:
            g = make_valid(g)
        c = g.intersection(cell2154)
        if c.is_empty:
            continue
        a = c.area
        code = f['properties'].get('code_cultu')
        ag += a
        if code in PERM:
            perm += a
        if code in ORCH:
            codes[code] = codes.get(code, 0) + a
    return ag, perm, sum(codes.values()), codes

def main(limit=None):
    done = set()
    try:
        with open(OUT) as fh:
            for r in csv.DictReader(fh):
                done.add(int(r['cell']))
    except FileNotFoundError:
        pass
    new = not done
    with open(OUT, 'a', newline='') as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(['cell','lon0','lat0','lon1','lat1','cell_area_m2','ag2018_m2','perm2018_m2','orch2018_m2','ag2024_m2','perm2024_m2','orch2024_m2','n2018','n2024'])
        n = 0
        for i, x0, y0, x1, y1, cx, cy in cells():
            if i in done:
                continue
            if limit is not None and n >= limit:
                break
            # cell polygon in 2154
            poly4326 = box(x0, y0, x1, y1)
            cell2154 = transform(to2154, poly4326)
            f18 = fetch_cell(2018, x0, y0, x1, y1)
            f24 = fetch_cell(2024, x0, y0, x1, y1)
            ag18, p18, o18, _ = aggregate(f18, cell2154)
            ag24, p24, o24, _ = aggregate(f24, cell2154)
            w.writerow([i, x0, y0, x1, y1, round(cell2154.area), round(ag18), round(p18), round(o18),
                        round(ag24), round(p24), round(o24), len(f18), len(f24)])
            fh.flush()
            n += 1
    print('done this run', n)

if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
