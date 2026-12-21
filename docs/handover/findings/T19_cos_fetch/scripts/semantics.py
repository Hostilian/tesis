import sys, json
sys.path.insert(0, "/tmp/tesis")
from pipeline.src import reference_cos as rc
from shapely.geometry import shape, box
from pyproj import Transformer
boxes={"alqueva":(-8.042, 37.907, -7.928, 37.997),"neves":(-8.01, 37.545, -7.925, 37.6),"bigQ_NE":(-7.871, 38.222, -7.814, 38.267),"bigQ_SE":(-7.871, 38.177, -7.814, 38.222)}
for name,bb in boxes.items():
  for coll in ["cos2018v4","cos2025v1"]:
    B=box(*bb)
    _,P=rc._fetch_one_bbox(coll,bb,500,120,1000); pid={f["id"]:f for f in P}
    U={}
    for q in rc._split_bbox(bb):
        _,fs=rc._fetch_one_bbox(coll,q,500,120,1000)
        for f in fs: U.setdefault(f["id"],f)
    extra=set(U)-set(pid); missing=set(pid)-set(U)
    out_par=[i for i,f in pid.items() if not shape(f["geometry"]).intersects(B)]
    print(name,coll,"parent",len(pid),"union",len(U),"extra",[(i,round(shape(U[i]["geometry"]).distance(B)*111000,2)) for i in extra],"missing",list(missing),"parent_outside",[(i,round(shape(pid[i]["geometry"]).distance(B)*111000,2)) for i in out_par],flush=True)
