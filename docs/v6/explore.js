// World layers for the version 6 globe: an "all included" catalogue in the spirit of
// God's Eye View (MIT, (c) 2026 Bilawal Sidhu, github.com/bilawalsidhu/gods-eye-view).
// Only keyless public feeds. No cameras, no people tracking. These layers are context,
// NOT thesis evidence. Every loader fails on its own: a dead feed shows "unavailable"
// and the rest of the globe keeps working (graceful degradation).
"use strict";
(function () {
  const TIMEOUT_MS = 15000;
  const day = new Date(Date.now() - 2 * 864e5).toISOString().slice(0, 10);
  const gibs = (layer, time, lvl, ext) =>
    `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/${layer}/default/${time}/GoogleMapsCompatible_Level${lvl}/{z}/{y}/{x}.${ext}`;
  const PC_DATA = "https://planetarycomputer.microsoft.com/api/data/v1";
  const PT_BOX = [-9.6, 36.9, -6.2, 42.2]; // mainland Portugal
  const IBERIA = { lamin: 35, lomin: -11, lamax: 44.5, lomax: 4 };

  // kind: "raster" (tiles) | "geojson" (fetched, optional refresh) | "sats" (TLE + satellite.js)
  const LAYERS = [
    { group: "Land cover and imagery", id: "wc", label: "ESA WorldCover 2021 land cover (mainland Portugal)", kind: "pcmosaic", opacity: 0.65, minzoom: 6, maxzoom: 14,
      search: { collections: ["esa-worldcover"], bbox: PT_BOX }, query: "collection=esa-worldcover&assets=map&colormap_name=esa-worldcover&format=png",
      src: "ESA WorldCover (CC BY 4.0) via Planetary Computer" },
    { group: "Land cover and imagery", id: "s2c18", label: "Sentinel-2 cloudless mosaic 2018", kind: "raster", maxzoom: 15,
      tiles: "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2018_3857/default/g/{z}/{y}/{x}.jpg", src: "EOX (CC BY-NC-SA 4.0)" },
    { group: "Land cover and imagery", id: "s2c24", label: "Sentinel-2 cloudless mosaic 2024", kind: "raster", maxzoom: 15,
      tiles: "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2024_3857/default/g/{z}/{y}/{x}.jpg", src: "EOX (CC BY-NC-SA 4.0)" },
    { group: "Land cover and imagery", id: "modis", label: `MODIS true colour, ${day}`, kind: "raster", maxzoom: 9,
      tiles: gibs("MODIS_Terra_CorrectedReflectance_TrueColor", day, 9, "jpg"), src: "NASA GIBS" },
    { group: "Land cover and imagery", id: "viirs", label: `VIIRS true colour, ${day}`, kind: "raster", maxzoom: 9,
      tiles: gibs("VIIRS_NOAA20_CorrectedReflectance_TrueColor", day, 9, "jpg"), src: "NASA GIBS" },
    { group: "Land cover and imagery", id: "night", label: "Night lights (Black Marble 2016)", kind: "raster", maxzoom: 8,
      tiles: gibs("VIIRS_Black_Marble", "2016-01-01", 8, "png"), src: "NASA GIBS" },
    { group: "Land cover and imagery", id: "sst", label: `Sea surface temperature, ${day}`, kind: "raster", maxzoom: 7, opacity: 0.7,
      tiles: gibs("GHRSST_L4_MUR_Sea_Surface_Temperature", day, 7, "png"), src: "NASA GIBS / JPL MUR" },
    { group: "Terrain and radar", id: "hill", label: "Terrain shading (Copernicus DEM 30 m, zoom in to see)", kind: "pcmosaic", minzoom: 8, maxzoom: 14, opacity: 0.55,
      search: { collections: ["cop-dem-glo-30"], bbox: PT_BOX }, query: "collection=cop-dem-glo-30&assets=data&algorithm=hillshade&buffer=3&format=png",
      src: "Copernicus DEM GLO-30 via Planetary Computer" },
    { group: "Terrain and radar", id: "elev", label: "Elevation, 0-600 m (Copernicus DEM, zoom in to see)", kind: "pcmosaic", minzoom: 8, maxzoom: 14, opacity: 0.6,
      search: { collections: ["cop-dem-glo-30"], bbox: PT_BOX }, query: "collection=cop-dem-glo-30&assets=data&rescale=0,600&colormap_name=terrain&format=png",
      src: "Copernicus DEM GLO-30 via Planetary Computer" },
    { group: "Terrain and radar", id: "s1a", label: "Sentinel-1 radar VV, 30 Aug 2018 (zoom in to see)", kind: "pcmosaic", minzoom: 8, maxzoom: 14,
      search: { collections: ["sentinel-1-rtc"], bbox: PT_BOX, datetime: "2018-08-30T00:00:00Z/2018-08-31T00:00:00Z" },
      query: "collection=sentinel-1-rtc&assets=vv&rescale=0,0.4&colormap_name=gray&format=png", src: "Sentinel-1 RTC via Planetary Computer" },
    { group: "Terrain and radar", id: "s1b", label: "Sentinel-1 radar VV, 29 Aug 2025 (zoom in to see)", kind: "pcmosaic", minzoom: 8, maxzoom: 14,
      search: { collections: ["sentinel-1-rtc"], bbox: PT_BOX, datetime: "2025-08-29T00:00:00Z/2025-08-30T00:00:00Z" },
      query: "collection=sentinel-1-rtc&assets=vv&rescale=0,0.4&colormap_name=gray&format=png", src: "Sentinel-1 RTC via Planetary Computer" },
    { group: "Hazards (live)", id: "fires", label: `Active fires (VIIRS), ${day}`, kind: "mvt", maxzoom: 8, color: "#ff3b1f",
      sourceLayer: "VIIRS_NOAA20_Thermal_Anomalies_375m_All",
      tiles: gibs("VIIRS_NOAA20_Thermal_Anomalies_375m_All", day, 8, "mvt"), src: "NASA FIRMS via GIBS" },
    { group: "Hazards (live)", id: "quakes", label: "Earthquakes, last 24 h", kind: "geojson", refresh: 300,
      url: "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson", color: "#ff5a36",
      radius: ["interpolate", ["linear"], ["coalesce", ["get", "mag"], 0], 0, 2, 7, 14],
      popup: p => `<b>M ${p.mag}</b> ${p.place || ""}<br>${new Date(p.time).toUTCString()}`, src: "USGS (public domain)" },
    { group: "Hazards (live)", id: "eonet", label: "Natural events (storms, volcanoes, fires)", kind: "geojson", refresh: 900,
      url: "https://eonet.gsfc.nasa.gov/api/v3/events/geojson?status=open&days=30", color: "#ffb000",
      popup: p => `<b>${p.title || "event"}</b><br>${Array.isArray(p.categories) ? p.categories.map(c => safe(c.title)).join(", ") : ""}`, src: "NASA EONET" },
    { group: "Space (live)", id: "eosats", label: "Earth-observation satellites now", kind: "sats", refresh: 30,
      url: "https://celestrak.org/NORAD/elements/gp.php?GROUP=resource&FORMAT=tle", color: "#7fdbff",
      track: /SENTINEL-2/, src: "CelesTrak + satellite.js" },
    { group: "Space (live)", id: "stations", label: "Space stations now (ISS, Tiangong)", kind: "sats", refresh: 15,
      url: "https://celestrak.org/NORAD/elements/gp.php?GROUP=stations&FORMAT=tle", color: "#ffffff", src: "CelesTrak + satellite.js" },
    { group: "Air (live)", id: "planes", label: "Aircraft over Iberia (public ADS-B)", kind: "geojson", refresh: 60,
      url: `https://opensky-network.org/api/states/all?lamin=${IBERIA.lamin}&lomin=${IBERIA.lomin}&lamax=${IBERIA.lamax}&lomax=${IBERIA.lomax}`,
      transform: openskyToGeojson, color: "#c6ff00", radius: 3,
      popup: p => `<b>${p.callsign || p.icao24}</b><br>${p.country}<br>alt ${p.alt ?? "–"} m`, src: "OpenSky Network (non-commercial)" },
    { group: "Context", id: "labels", label: "Place names and borders", kind: "raster", maxzoom: 18,
      tiles: "https://services.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}", src: "Esri" },
    { group: "Context", id: "topo", label: "Topographic map", kind: "raster", maxzoom: 17, opacity: 0.8,
      tiles: "https://a.tile.opentopomap.org/{z}/{x}/{y}.png", src: "OpenTopoMap (CC BY-SA), OSM" },
  ];

  function openskyToGeojson(j) {
    return { type: "FeatureCollection", features: (j.states || []).filter(s => s[5] != null && s[6] != null).map(s => ({
      type: "Feature", geometry: { type: "Point", coordinates: [s[5], s[6]] },
      properties: { icao24: s[0], callsign: (s[1] || "").trim(), country: s[2], alt: s[7] != null ? Math.round(s[7]) : null } })) };
  }

  async function fetchT(url, asText, opts) {
    const ctl = new AbortController();
    const t = setTimeout(() => ctl.abort(), TIMEOUT_MS);
    try {
      const r = await fetch(url, { ...(opts || {}), signal: ctl.signal });
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      return asText ? r.text() : r.json();
    } finally { clearTimeout(t); }
  }

  function satsToGeojson(tle, trackRe) {
    const sat = window.satellite;
    if (!sat) throw new Error("satellite.js not loaded");
    const lines = tle.split(/\r?\n/).map(s => s.trim()).filter(Boolean);
    const now = new Date();
    const feats = [];
    for (let i = 0; i + 2 < lines.length + 1; i += 3) {
      const name = lines[i], rec = sat.twoline2satrec(lines[i + 1] || "", lines[i + 2] || "");
      const ll = d => { const pv = sat.propagate(rec, d); if (!pv || !pv.position) return null;
        const g = sat.eciToGeodetic(pv.position, sat.gstime(d));
        return [sat.degreesLong(g.longitude), sat.degreesLat(g.latitude), g.height]; };
      const p = ll(now);
      if (!p || Number.isNaN(p[0])) continue;
      feats.push({ type: "Feature", geometry: { type: "Point", coordinates: [p[0], p[1]] }, properties: { name, km: Math.round(p[2]) } });
      if (trackRe && trackRe.test(name)) {
        const pts = [];
        for (let m = -45; m <= 45; m += 1) { const q = ll(new Date(now.getTime() + m * 6e4)); if (q) pts.push([q[0], q[1]]); }
        // split where the track crosses the antimeridian
        const segs = [[]];
        pts.forEach((q, k) => { if (k && Math.abs(q[0] - pts[k - 1][0]) > 180) segs.push([]); segs[segs.length - 1].push(q); });
        feats.push({ type: "Feature", geometry: { type: "MultiLineString", coordinates: segs.filter(s => s.length > 1) }, properties: { name: name + " track (±45 min)" } });
      }
    }
    return { type: "FeatureCollection", features: feats };
  }

  // Remote properties are untrusted; escape before inserting into a popup.
  const safe = value => String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  function init(map) {
    const box = document.getElementById("world-layers");
    if (!box) return;
    const st = {}, generation = {};
    const enabled = L => document.getElementById(`wl-${L.id}`)?.checked === true;
    const setStatus = (L, s, why) => { st[L.id] = s; const el = document.getElementById(`wl-st-${L.id}`);
      if (el) { el.textContent = s; el.title = why || ""; el.className = `wl-st wl-${s}`; } };

    async function load(L) {
      if (!enabled(L)) return;
      const run = generation[L.id] = (generation[L.id] || 0) + 1;
      const current = () => enabled(L) && generation[L.id] === run;
      setStatus(L, "loading");
      try {
        if (L.kind === "raster") {
          if (!map.getSource(`wl-${L.id}`)) {
            map.addSource(`wl-${L.id}`, { type: "raster", tiles: [L.tiles], tileSize: 256, minzoom: L.minzoom || 0, maxzoom: L.maxzoom, ...(L.search ? {bounds: PT_BOX} : {}), attribution: L.src });
            map.addLayer({ id: `wl-${L.id}`, type: "raster", source: `wl-${L.id}`, paint: { "raster-opacity": L.opacity ?? 0.9 } }, firstCaseLayer());
          }
          setStatus(L, map.isSourceLoaded(`wl-${L.id}`) && map.getZoom() >= (L.minzoom || 0) ? "on" : "loading", "Coverage depends on location and zoom");
          return;
        }
        if (L.kind === "pcmosaic") {
          // Planetary Computer: register a STAC search once, then use its tile endpoint.
          if (!L.tiles) {
            const r = await fetchT(`${PC_DATA}/mosaic/register`, false, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(L.search) });
            if (!current()) return;
            L.tiles = `${PC_DATA}/mosaic/${r.searchid}/tiles/WebMercatorQuad/{z}/{x}/{y}@1x?${L.query}`;
          }
          L.kind = "raster";
          return load(L);
        }
        if (L.kind === "mvt") {
          if (!map.getSource(`wl-${L.id}`)) {
            map.addSource(`wl-${L.id}`, { type: "vector", tiles: [L.tiles], maxzoom: L.maxzoom, attribution: L.src });
            map.addLayer({ id: `wl-${L.id}`, type: "circle", source: `wl-${L.id}`, "source-layer": L.sourceLayer,
              paint: { "circle-color": L.color, "circle-radius": 3, "circle-opacity": 0.85 } });
          }
          setStatus(L, map.isSourceLoaded(`wl-${L.id}`) && map.getZoom() >= (L.minzoom || 0) ? "on" : "loading", "Coverage depends on location and zoom");
          return;
        }
        const data = L.kind === "sats" ? satsToGeojson(await fetchT(L.url, true), L.track)
          : (L.transform ? L.transform(await fetchT(L.url)) : await fetchT(L.url));
        if (!current()) return;
        const src = map.getSource(`wl-${L.id}`);
        if (src) src.setData(data);
        else {
          map.addSource(`wl-${L.id}`, { type: "geojson", data, attribution: L.src });
          map.addLayer({ id: `wl-${L.id}-line`, type: "line", source: `wl-${L.id}`, filter: ["!=", ["geometry-type"], "Point"],
            paint: { "line-color": L.color, "line-width": 1.5, "line-dasharray": [2, 2] } });
          map.addLayer({ id: `wl-${L.id}`, type: "circle", source: `wl-${L.id}`, filter: ["==", ["geometry-type"], "Point"],
            paint: { "circle-color": L.color, "circle-radius": L.radius || 4, "circle-stroke-color": "#000", "circle-stroke-width": 0.5 } });
          map.on("click", `wl-${L.id}`, e => {
            const p = Object.fromEntries(Object.entries(e.features[0].properties || {}).map(([k,v]) => [k, Array.isArray(v) ? v : safe(v)]));
            const html = L.popup ? L.popup(p) : `<b>${p.name || ""}</b>${p.km ? `<br>${p.km} km up` : ""}`;
            new maplibregl.Popup().setLngLat(e.lngLat).setHTML(html + `<br><span class="muted">${L.src} · live context, not evidence</span>`).addTo(map);
          });
        }
        setStatus(L, "on", `${data.features.length} features (zero is a valid response)`);
        if (L.refresh && !L.timer) L.timer = setInterval(() => enabled(L) && load(L), L.refresh * 1000);
      } catch (e) {
        if (current()) setStatus(L, "unavailable", String(e.message || e));
      }
    }
    function firstCaseLayer() {
      const l = map.getStyle().layers.find(x => /-(after|before|delta|change|cos|patches-fill)$/.test(x.id) || x.id === "aoi-line");
      return l ? l.id : undefined;
    }
    function hide(L) {
      generation[L.id] = (generation[L.id] || 0) + 1;
      if (L.timer) { clearInterval(L.timer); L.timer = null; }
      [`wl-${L.id}`, `wl-${L.id}-line`].forEach(id => map.getLayer(id) && map.setLayoutProperty(id, "visibility", "none"));
      setStatus(L, "off");
    }
    async function show(L) {
      errs[L.id] = 0;
      [`wl-${L.id}`, `wl-${L.id}-line`].forEach(id => map.getLayer(id) && map.setLayoutProperty(id, "visibility", "visible"));
      await load(L);
    }

    // Tile layers fail per tile, not per request: turn repeated tile errors into "unavailable".
    const errs = {};
    map.on("error", e => {
      const id = (e.sourceId || "").replace(/^wl-/, "");
      const L = LAYERS.find(x => x.id === id);
      if (!L || !enabled(L)) return;
      errs[id] = (errs[id] || 0) + 1;
      if (errs[id] >= 1) setStatus(L, "unavailable", String((e.error && e.error.message) || "tile errors"));
    });

    map.on("sourcedata", e => {
      const id = (e.sourceId || "").replace(/^wl-/, "");
      const L = LAYERS.find(x => x.id === id);
      if (!L || !enabled(L) || st[id] !== "loading" || !e.isSourceLoaded || !["raster","mvt"].includes(L.kind)) return;
      if (L.minzoom && map.getZoom() < L.minzoom) {
        setStatus(L, "loading", "Zoom to level " + L.minzoom + " or closer to request imagery");
        return;
      }
      if (!errs[id]) setStatus(L, "on", "Source reports loaded; this does not guarantee coverage at every location");
    });
    let group = "";
    LAYERS.forEach(L => {
      if (L.group !== group) { group = L.group; const h = document.createElement("h3"); h.textContent = group; box.appendChild(h); }
      const lab = document.createElement("label");
      lab.className = "layer";
      lab.innerHTML = `<input type="checkbox" id="wl-${L.id}"> <span>${L.label} <span class="muted">· ${L.src}</span> <span id="wl-st-${L.id}" class="wl-st wl-off">off</span></span>`;
      lab.querySelector("input").addEventListener("change", e => (e.target.checked ? show(L) : hide(L)));
      box.appendChild(lab);
    });
    const setAll = on => LAYERS.forEach(L => { const cb = document.getElementById(`wl-${L.id}`); if (cb.checked !== on) { cb.checked = on; on ? show(L) : hide(L); } });
    document.getElementById("wl-all").addEventListener("click", () => setAll(true));
    document.getElementById("wl-none").addEventListener("click", () => setAll(false));
  }

  window.addEventListener("v6-map-ready", e => init(e.detail));
})();
