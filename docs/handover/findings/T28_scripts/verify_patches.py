from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"]); pg=b.new_page(viewport={"width":1366,"height":900})
    pg.route(lambda u: not u.startswith("http://127.0.0.1"), lambda r: r.fulfill(body=b"", status=204))
    pg.goto("http://127.0.0.1:8765/case-study/#neves_corvo_mine", wait_until="networkidle"); pg.wait_for_timeout(1000)
    pg.check("#ly-patches"); pg.wait_for_timeout(300)
    pg.evaluate("(()=>{const ls=[];map.eachLayer(l=>{if(l.feature&&l.openPopup)ls.push(l)});ls[0].openPopup();})()")
    pg.wait_for_timeout(300)
    print(pg.evaluate("[...document.querySelectorAll('.leaflet-popup-content .muted')].map(e=>e.textContent+' '+getComputedStyle(e).color)"))
    print(pg.evaluate("[...document.querySelectorAll('.leaflet-image-layer')].map(i=>i.alt)"))
    print(pg.evaluate("[...document.querySelectorAll('#figures img')].map(i=>i.alt)")[:2])
    b.close()
