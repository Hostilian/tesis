"""Browser check for optional global context feeds; provider outages are recorded separately."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import functools
import http.server
import threading

ROOT = Path('docs').resolve()
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        self.links.extend(v for k,v in attrs if k == 'href' and v)

for name in ['index.html','index7.html','versions.html','soil5.html','index6-globe.html','evidence.html','case-study/index.html','research-convergence/index.html']:
    path = ROOT/name
    parser = Links()
    parser.feed(path.read_text(encoding='utf-8'))
    for href in parser.links:
        u = urlsplit(href)
        if u.scheme or u.netloc or not u.path or u.path.startswith('/'):
            continue
        target = path.parent / unquote(u.path)
        assert target.exists(), (name, href)
print('Local link audit passed for eight research pages', flush=True)

class Server(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server = http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Server,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True,args=['--enable-unsafe-swiftshader'])
    page=browser.new_page(viewport={'width':1440,'height':1000})
    errors=[]
    page.on('pageerror', lambda e:errors.append(str(e)))
    page.goto(url+'index6-globe.html',wait_until='domcontentloaded')
    page.locator('#wl-wc').wait_for(timeout=45000)
    ids=page.locator('#world-layers input[type=checkbox]').evaluate_all('(els)=>els.map(e=>e.id)')
    # Trigger real requests, then disable quickly to exercise stale response handling.
    for id in ids:
        page.locator('#'+id).check()
    page.wait_for_timeout(17000)
    print('Context provider statuses:',page.locator('[id^="wl-st-"]').evaluate_all('(els)=>els.map(e=>[e.id,e.textContent,e.title])'),flush=True)
    for id in ids:
        page.locator('#'+id).uncheck()
    for id in ["wl-quakes","wl-eonet","wl-eosats","wl-planes"]:
        page.locator("#"+id).check()
        page.locator("#"+id).uncheck()
    # A pending source must not reappear after being disabled.
    page.wait_for_timeout(16000)
    assert page.locator('[id^="wl-st-"]').evaluate_all('(els)=>els.every(e=>e.textContent==="off")')
    assert not errors,errors
    print(f'{len(ids)} context controls: off state stable, zero uncaught JS errors',flush=True)
    browser.close()
