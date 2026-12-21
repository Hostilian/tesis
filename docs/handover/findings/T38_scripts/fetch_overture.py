"""Fetch Overture Maps base/land_use features (OSM-derived, ODbL) intersecting a box (default Alqueva; optional 3rd arg W,S,E,N).
Uses row-group bbox statistics so only matching row groups are downloaded."""
import json, sys, pyarrow.parquet as pq, pyarrow.fs as pafs, shapely.wkb, shapely.geometry as sg
rel, out = sys.argv[1], sys.argv[2]
W,S,E,N = (map(float, sys.argv[3].split(",")) if len(sys.argv) > 3 else (-8.042, 37.907, -7.928, 37.997))
fs = pafs.S3FileSystem(anonymous=True, region="us-west-2")
base = f"overturemaps-us-west-2/release/{rel}/theme=base/type=land_use/"
files = [f.path for f in fs.get_file_info(pafs.FileSelector(base)) if f.path.endswith(".parquet")]
feats=[]
for path in files:
    pf = pq.ParquetFile(path, filesystem=fs)
    md = pf.metadata
    names = [md.schema.column(i).path for i in range(md.num_columns)]
    ix = {n:names.index(n) for n in ["bbox.xmin","bbox.xmax","bbox.ymin","bbox.ymax"]}
    rgs=[]
    for r in range(md.num_row_groups):
        st = {k: md.row_group(r).column(i).statistics for k,i in ix.items()}
        if st["bbox.xmin"].min < E and st["bbox.xmax"].max > W and st["bbox.ymin"].min < N and st["bbox.ymax"].max > S:
            rgs.append(r)
    if not rgs: continue
    t = pf.read_row_groups(rgs, columns=["id","subtype","class","bbox","geometry","sources"]).to_pylist()
    for row in t:
        b=row["bbox"]
        if not (b["xmin"]<E and b["xmax"]>W and b["ymin"]<N and b["ymax"]>S): continue
        g = shapely.wkb.loads(row["geometry"])
        feats.append({"type":"Feature","geometry":sg.mapping(g),"properties":{
            "overture_id":row["id"],"subtype":row["subtype"],"class":row["class"],
            "osm_record":[s.get("record_id") for s in (row["sources"] or [])],
            "osm_update_time":[str(s.get("update_time")) for s in (row["sources"] or [])]}})
    print(path.split('/')[-1], len(rgs), "row groups,", len(feats), "features so far", flush=True)
json.dump({"type":"FeatureCollection","overture_release":rel,"licence":"ODbL 1.0, (c) OpenStreetMap contributors, via Overture Maps Foundation","bbox":[W,S,E,N],"features":feats}, open(out,"w"))
print("total", len(feats))
