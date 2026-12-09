from playwright.sync_api import sync_playwright
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode
from urllib.request import urlopen
from io import BytesIO
from PIL import Image
import threading,http.server,functools,json
root=Path('docs').resolve()
assert (root/'index.html').read_bytes()==(root/'index7.html').read_bytes()
assert (root/'index2.html').is_file()
class Server(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Server,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
props=['phh2o','soc','nitrogen','clay','sand','silt','bdod','cfvo','cec','cos2018v4-s2','cos2025v1-s2']
def check(k):
 cos=k.startswith('cos')
 base='https://geo2.dgterritorio.gov.pt/geoserver/COS-S2/wms?' if cos else f'https://maps.isric.org/mapserv?map=/map/{k}.map&'
 layer=k if cos else k+'_0-5cm_mean'
 def fetch(params):
  with urlopen(base+urlencode(params),timeout=15) as r:
   im=Image.open(BytesIO(r.read())).convert('RGBA')
   return [r.status,im.size,im.getchannel('A').getbbox() is not None]
 try:
  result=fetch(dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',LAYERS=layer,STYLES='',SRS='EPSG:4326',BBOX='-8.05,38.55,-7.96,38.64',WIDTH=256,HEIGHT=256,FORMAT='image/png',TRANSPARENT='TRUE'))
  legend=fetch(dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetLegendGraphic',LAYER=layer,FORMAT='image/png'))
  return k,result,legend
 except Exception as e: return k,str(e)
with ThreadPoolExecutor(max_workers=8) as pool:
 for row in pool.map(check,props):
  print('WMS',row,flush=True)
  assert len(row)==3 and row[1][0]==200 and row[1][2] and row[2][0]==200 and row[2][2],row
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='chrome',headless=True,args=['--enable-unsafe-swiftshader'])
 for w,h in [(1440,1000),(390,844)]:
  page=browser.new_page(viewport={'width':w,'height':h},accept_downloads=True)
  errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
  page.goto(url,wait_until='domcontentloaded')
  page.wait_for_function('() => typeof anomaliesData !== "undefined" && anomaliesData.length>0')
  assert page.locator('body').get_attribute('data-version')=='7'
  assert page.locator('#btn-export-report').is_disabled()
  assert page.locator('#btn-layer-portugal').get_attribute('aria-pressed')=='true'
  assert page.evaluate('map.hasLayer(satelliteBasemapLayer)')
  for region in ['lithium','mining','ntl']:
   page.locator('#btn-layer-'+region).click()
   assert page.locator('#btn-export-report').is_enabled()
   assert page.locator('#btn-layer-'+region).get_attribute('aria-pressed')=='true'
  for band in ['rgb','fc','agri','geol','swir','atmos']:
   page.locator('#btn-band-'+band).click()
   assert page.locator('#btn-band-'+band).get_attribute('aria-pressed')=='true'
  page.locator('#v7-compare-range').fill('25')
  assert abs(page.evaluate('sliderSplitPercent')-.25)<.01
  with page.expect_download() as dl: page.locator('#btn-export-report').click()
  assert json.loads(Path(dl.value.path()).read_text())['evidence_class']=='synthetic demonstration'
  with page.expect_download() as dl: page.locator('#btn-export-viewport').click()
  assert dl.value.suggested_filename.endswith('.geojson')
  page.locator('#btn-layer-portugal').click()
  assert abs(page.evaluate('map.getCenter().lat')-38.595)<.01
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
  assert not errors,errors
  page.goto(url,wait_until='domcontentloaded');page.wait_for_timeout(1200)
  page.screenshot(path=f'v7-final-home-{w}.png')
  print(f'V7 home {w}: demo regions, all spectral modes, compare, downloads, Portugal, overflow, JS OK',flush=True)
  page.close()
 page=browser.new_page(viewport={'width':1440,'height':1000})
 page.goto(url+'soil5.html',wait_until='domcontentloaded')
 page.wait_for_function('() => document.querySelector("#soil-layer").options.length===12')
 page.locator('#soil-basemap').select_option('street');page.locator('#soil-basemap').select_option('satellite')
 for k in props:
  page.locator('#soil-layer').select_option(k)
  assert page.locator('#soil-legend').is_visible()
  page.locator('#soil-opacity').fill('30')
 page.locator('#soil-layer').select_option('')
 assert page.locator('#soil-legend').is_hidden()
 print('Soil: 11 selector/legend/opacity states and basemap switches OK',flush=True)
 page.goto(url+'index6-globe.html',wait_until='domcontentloaded')
 page.locator('#cases button').first.wait_for(timeout=45000)
 print('Globe cases',page.locator('#cases button').all_text_contents(),flush=True)
 for b in page.locator('#cases button').all():
  b.click();page.wait_for_timeout(300)
  for checkbox in page.locator('#layers input[type=checkbox]').all():
   checkbox.click();checkbox.click()
 print('Globe case and layer toggle interactions OK',flush=True)
 browser.close()
