/* Sentinel-2 NDVI at one point, one value per calendar month.
 * Public data only: Element84 Earth Search (STAC, Sentinel-2 L2A, Copernicus open licence).
 * Libraries and code (MIT, vendored in ./vendor): geotiff.js 3.0.5 (EOX IT Services GmbH);
 * UTM projection from God's Eye View (gev-utm.js, Bilawal Sidhu), checked against proj4js to nanometres.
 * Method, stated on the page too:
 *   - per month, keep the scene with the lowest eo:cloud_cover (under 30 %);
 *   - mask pixels with the Scene Classification layer (SCL): no data, saturated, cloud shadow,
 *     cloud medium/high, cirrus and unclassified are dropped;
 *   - NDVI = (NIR - Red) / (NIR + Red) on the 3 x 3 pixel window around the point, median of the
 *     valid pixels; a window needs at least 5 valid pixels;
 *   - reflectance = (DN + BOA offset) / 10000, offset -1000 for processing baseline 04.00 and later.
 * NDVI describes surface greenness. It does not say why (crop, irrigation, fallow, bare soil).
 * Every failure is returned as a reason; nothing is filled in.
 */
(function () {
  "use strict";
  var STAC = "https://earth-search.aws.element84.com/v1/search";
  var MAX_PAGES = 6;
  var BAD_SCL = [0, 1, 3, 8, 9, 10];

  function searchItems(lon, lat, from, to, signal) {
    var body = {
      collections: ["sentinel-2-l2a"],
      intersects: { type: "Point", coordinates: [lon, lat] },
      datetime: from + "T00:00:00Z/" + to + "T23:59:59Z",
      query: { "eo:cloud_cover": { lt: 30 } },
      limit: 100
    };
    var items = [];
    function page(url, method, payload, n) {
      var opts = { method: method, signal: signal, headers: { "content-type": "application/json" } };
      if (payload) opts.body = JSON.stringify(payload);
      return fetch(url, opts).then(function (r) {
        if (!r.ok) throw new Error("catalogue HTTP " + r.status);
        return r.json();
      }).then(function (j) {
        (j.features || []).forEach(function (f) { items.push(f); });
        var next = (j.links || []).filter(function (l) { return l.rel === "next"; })[0];
        if (next && n < MAX_PAGES) {
          var p = next.body ? Object.assign({}, next.body) : null;
          return page(next.href, next.method || "GET", p, n + 1);
        }
        return items;
      });
    }
    return page(STAC, "POST", body, 1);
  }

  // one best scene per calendar month
  function bestPerMonth(items) {
    var best = {};
    items.forEach(function (it) {
      var d = (it.properties.datetime || "").slice(0, 7);
      if (!d) return;
      var cc = it.properties["eo:cloud_cover"];
      if (typeof cc !== "number") return;
      if (!best[d] || cc < best[d].properties["eo:cloud_cover"]) best[d] = it;
    });
    return Object.keys(best).sort().map(function (k) { return best[k]; });
  }

  // read a 3 x 3 window around (lon, lat) from one COG band; returns flat array or throws
  function window3x3(href, epsg, lon, lat) {
    return GeoTIFF.fromUrl(href).then(function (tiff) { return tiff.getImage(); }).then(function (img) {
      var xy = gevUTM.lonLatToUtm(lon, lat, gevUTM.utmFromEpsg(epsg));
      var o = img.getOrigin(), r = img.getResolution();
      var col = Math.floor((xy[0] - o[0]) / r[0]);
      var row = Math.floor((xy[1] - o[1]) / r[1]);
      var w = img.getWidth(), h = img.getHeight();
      if (col < 1 || row < 1 || col >= w - 1 || row >= h - 1) throw new Error("point outside scene");
      return img.readRasters({ window: [col - 1, row - 1, col + 2, row + 2], samples: [0], interleave: true }).then(function (arr) {
        return Array.from(arr);
      });
    });
  }

  function median(a) {
    if (!a.length) return null;
    var s = a.slice().sort(function (x, y) { return x - y; });
    var m = s.length >> 1;
    return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
  }

  function monthValue(item, lon, lat) {
    var p = item.properties, epsg = p["proj:epsg"], base = parseFloat(p["s2:processing_baseline"] || "0");
    var a = item.assets || {};
    if (!epsg || !a.red || !a.nir || !a.scl) return Promise.reject(new Error("scene lacks red, nir, scl or proj:epsg"));
    var off = base >= 4 ? -1000 : 0;
    return Promise.all([
      window3x3(a.red.href, epsg, lon, lat),
      window3x3(a.nir.href, epsg, lon, lat),
      window3x3(a.scl.href, epsg, lon, lat)
    ]).then(function (res) {
      var red = res[0], nir = res[1], scl = res[2];
      var vals = [];
      for (var i = 0; i < 9; i++) {
        if (BAD_SCL.indexOf(scl[i]) !== -1) continue;
        var rr = red[i], nn = nir[i];
        if (!rr || !nn) continue;
        var R = (rr + off) / 10000, N = (nn + off) / 10000;
        if (N + R <= 0) continue;
        vals.push((N - R) / (N + R));
      }
      if (vals.length < 5) return { ndvi: null, valid: vals.length, reason: "masked (cloud, shadow or no data)" };
      return { ndvi: median(vals), valid: vals.length, reason: null };
    });
  }

  // Public entry. Calls onProgress(text) and resolves with { points, failures, scenes, notes }.
  function run(lat, lon, from, to, ctl) {
    var signal = ctl && ctl.signal; // aborts the catalogue search; scene reads check no signal
    var progress = (ctl && ctl.onProgress) || function () {};
    progress("Searching Sentinel-2 scenes…");
    return searchItems(lon, lat, from, to, signal).then(function (items) {
      var scenes = bestPerMonth(items);
      if (!scenes.length) return { points: [], failures: 0, scenes: 0, notes: "No Sentinel-2 scene under 30 % cloud for this point in " + from.slice(0, 4) + "–" + to.slice(0, 4) + "." };
      var points = new Array(scenes.length), failures = 0, done = 0, idx = 0, WORKERS = 4;
      function one(i) {
        var it = scenes[i];
        var base = { month: it.properties.datetime.slice(0, 7), date: it.properties.datetime.slice(0, 10), cloud: it.properties["eo:cloud_cover"] };
        return monthValue(it, lon, lat).then(function (v) {
          points[i] = Object.assign(base, { ndvi: v.ndvi, valid: v.valid, reason: v.reason });
        }, function (e) {
          failures++;
          points[i] = Object.assign(base, { ndvi: null, valid: 0, reason: e.message });
        }).then(function () {
          done++;
          progress("Reading " + done + " of " + scenes.length + " months…");
        });
      }
      function worker() {
        if (idx >= scenes.length) return Promise.resolve();
        var i = idx++;
        return one(i).then(worker);
      }
      var pool = [];
      for (var w = 0; w < WORKERS; w++) pool.push(worker());
      return Promise.all(pool).then(function () {
        return { points: points, failures: failures, scenes: scenes.length, notes: "" };
      });
    });
  }

  window.FarmNDVI = { run: run };
})();
