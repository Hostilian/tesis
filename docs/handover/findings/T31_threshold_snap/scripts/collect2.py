import json, csv, sys
rows=[]
for c in ("alqueva_olive","neves_corvo_mine"):
    for l in ("config","fine01","fine005","exact"):
        d=f"/tmp/w/runs/{c}-{l}/docs/case-study/data/{c}"
        r=json.load(open(f"{d}/results.json")); rb=json.load(open(f"{d}/robustness.json"))
        ind=json.load(open(f"{d}/independent_check.json"))
        mp, sp = rb["date_pairs"]["main_pair"], rb["date_pairs"]["second_pair"]
        def f1(p):
            ca=p["cos_agreement"]
            for k,v in ca.items():
                if isinstance(v,dict) and "f1" in v: return k, round(v["f1"],4), round(v.get("precision",float('nan')),4), round(v.get("recall",float('nan')),4)
                if isinstance(v,dict) and "pixel_level" in v: return k, round(v["pixel_level"]["f1"],4), None, None
            return ca
        ov=rb["date_pairs"]["increase_overlap_main_vs_second"]["each_pair_at_own_threshold"]
        bs=rb["bootstrap"]["results"]
        b1=bs.get("pixel, 1000 m blocks",{})
        row=dict(case=c,option=l,p99=round(r["index_summary"]["abs_delta_control_p99"],6),threshold=round(r["threshold"]["value"],6),
            inc=r["change"]["increase_area_ha"],dec=r["change"]["decrease_area_ha"],ctrl_share=round(r["change"]["control_flagged_share_at_threshold"],5),
            ind_match=ind["all_match"],main_f1=f1(mp),
            sp_p99=round(sp["abs_delta_control_p99"],5),sp_t=round(sp["threshold"]["value"],5),sp_inc=sp["increase_area_ha"],sp_dec=sp["decrease_area_ha"],sp_f1=f1(sp),
            jacc=ov.get("jaccard"), bs1000={k:b1.get(k) for k in list(b1)[:12]})
        if c=="alqueva_olive":
            cos=json.load(open(f"{d}/reference_cos.json"))["new_permanent_crop_vs_ndvi_increase"]
            row["cos_pix"]=(round(cos["pixel_level"]["precision"],4),round(cos["pixel_level"]["recall"],4),round(cos["pixel_level"]["f1"],4)); row["cos_poly_f1"]=round(cos["polygon_level"]["f1"],4)
        rows.append(row); print(json.dumps(row))
