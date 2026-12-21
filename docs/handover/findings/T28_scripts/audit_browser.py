import json, sys, asyncio
from playwright.async_api import async_playwright
AXE=open("/tmp/npm/axe/package/axe.min.js").read()
async def run(case, width):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg=await b.new_page(viewport={"width":width,"height":900})
        reqs=[]; errs=[]
        pg.on("console", lambda m: errs.append(m.text) if m.type=="error" else None)
        pg.on("requestfinished", lambda r: reqs.append(r))
        pg.on("requestfailed", lambda r: errs.append("FAILED "+r.url[:100]))
        await pg.goto(f"http://127.0.0.1:8765/case-study/#{case}", wait_until="networkidle")
        await pg.wait_for_timeout(1500)
        sizes=[]
        for r in reqs:
            if r.url.startswith("http://127.0.0.1"):
                try:
                    body=await (await r.response()).body(); sizes.append((r.url.replace("http://127.0.0.1:8765/",""), len(body)))
                except Exception as e: sizes.append((r.url, -1))
        # scroll aside to load lazy figures
        await pg.evaluate("document.getElementById('details').scrollTop=1e6; window.scrollTo(0,1e6)")
        await pg.wait_for_timeout(1500)
        await pg.add_script_tag(content=AXE)
        ax=await pg.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa','best-practice']}).then(r=>r.violations.map(v=>({id:v.id,impact:v.impact,n:v.nodes.length,help:v.help,t:v.nodes.slice(0,3).map(x=>x.target.join(' ')+' :: '+(x.failureSummary||'').slice(0,160))})))")
        # popup muted color
        await pg.evaluate("""(()=>{const pc=document.createElement('div');pc.className='leaflet-popup-content';pc.innerHTML='<span class=muted id=pm>x</span>';document.body.appendChild(pc);})()""")
        pm=await pg.evaluate("getComputedStyle(document.getElementById('pm')).color")
        imgs=await pg.evaluate("[...document.images].map(i=>[i.getAttribute('src'),i.alt]).filter(x=>!x[0].includes('/lf/'))")
        hdr=await pg.evaluate("[...document.querySelectorAll('header a')].map(a=>[a.textContent,a.getAttribute('href'),getComputedStyle(a).color])")
        await b.close()
        return dict(case=case,width=width,errs=errs,sizes=sizes,axe=ax,popup_muted=pm,imgs=[i for i in imgs if 'arcgis' not in (i[0] or '')][:20],hdr=hdr)
async def focus_test():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg=await b.new_page()
        await pg.route("**/patches.geojson", lambda r: asyncio.ensure_future(delayed(r)))
        await pg.goto("http://127.0.0.1:8765/case-study/#alqueva_olive")
        await pg.wait_for_selector("#ly-change")
        await pg.focus("#ly-change")
        before=await pg.evaluate("document.activeElement.id")
        await pg.wait_for_timeout(3500)
        after=await pg.evaluate("document.activeElement.tagName+'#'+document.activeElement.id")
        await b.close(); return before, after
async def delayed(r):
    await asyncio.sleep(2); await r.continue_()
async def main():
    out=[]
    for c,w in [("alqueva_olive",1366),("neves_corvo_mine",1366),("alqueva_olive",375)]:
        out.append(await run(c,w))
    out.append({"focus_test":await focus_test()})
    json.dump(out, open("/tmp/scripts/audit_out.json","w"), indent=1)
asyncio.run(main())
