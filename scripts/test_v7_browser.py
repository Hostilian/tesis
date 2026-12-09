from playwright.sync_api import sync_playwright
from pathlib import Path
import threading, http.server, functools
root=Path('docs').resolve()
class Server(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Server,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True)
 for w,h in [(1440,1000),(390,844)]:
  page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1, reduced_motion='reduce')
  errors=[]
  page.on('pageerror',lambda e: errors.append(str(e)))
  page.goto(url+'index7.html',wait_until='domcontentloaded',timeout=60000)
  page.locator('#map.leaflet-container').wait_for(timeout=30000)
  page.wait_for_timeout(1500)
  assert page.locator('#btn-basemap-sat').get_attribute('aria-pressed')=='true'
  assert page.evaluate('map.hasLayer(satelliteBasemapLayer)')
  page.locator('#btn-basemap-dark').click()
  assert page.evaluate('map.hasLayer(darkBasemapLayer)')
  page.locator('#btn-basemap-sat').click()
  assert page.evaluate('map.hasLayer(satelliteBasemapLayer)')
  page.locator('#btn-toggle-heatmap').click()
  page.locator('#btn-toggle-heatmap').click()
  page.locator('#timeline-slider').fill('2')
  page.locator('#timeline-slider').fill('4')
  assert page.locator('#explorer').count()==1
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'), 'horizontal overflow'
  page.locator('#explorer').scroll_into_view_if_needed()
  page.screenshot(path=f'v7-{w}.png')
  print(f'{w}x{h}: basemaps, heatmap, timeline, overflow OK; errors={errors}; loaded tiles={page.locator("#map .leaflet-tile-loaded").count()}',flush=True)
  assert not errors, errors
  page.close()
 for path in ['soil5.html','index6-globe.html','case-study/index.html','evidence.html','nitrogen-check.html','versions.html']:
  assert browser.new_context().request.get(url+path).ok,path
 print('All six research destinations returned HTTP 200',flush=True)
 browser.close()
