import json,sys,time,urllib.request,urllib.parse,re
out=sys.argv[1]; dois=sys.argv[2:]
res={}
try: res=json.load(open(out))
except Exception: pass
for d in dois:
    if d in res and res[d].get("ok"): continue
    for attempt in range(6):
        try:
            req=urllib.request.Request("https://api.crossref.org/works/"+urllib.parse.quote(d),headers={"User-Agent":"doi-check/1.0"})
            with urllib.request.urlopen(req,timeout=40) as r: m=json.load(r)["message"]
            res[d]={"ok":True,"title":(m.get("title") or [""])[0],"journal":(m.get("container-title") or [""])[0],
              "year":(m.get("issued",{}).get("date-parts") or [[None]])[0][0],
              "authors":[a.get("family","") for a in m.get("author",[])][:6],
              "abstract":re.sub(r"<[^>]+>","",m.get("abstract","") or "")}
            break
        except urllib.error.HTTPError as e:
            if e.code==404: res[d]={"ok":False,"err":"404"}; break
            time.sleep(5*(attempt+1))
        except Exception as e:
            res[d]={"ok":False,"err":str(e)}; time.sleep(5)
    time.sleep(1.5)
    json.dump(res,open(out,"w"),indent=1,ensure_ascii=False)
for d in dois:
    r=res.get(d,{}); print(d,"|",r.get("year"),"|",r.get("journal","")[:40],"|",r.get("title",r.get("err"))[:110],"| abs:",len(r.get("abstract","")))
