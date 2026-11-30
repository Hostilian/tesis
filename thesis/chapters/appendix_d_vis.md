<!-- AI-assisted factual update 2026-11-30: pending supervisor permission -->
# Appendix D: Supplementary Visualizations

This appendix lists the map pages published with the thesis and what each one shows. It describes the interface only. The numbers the pages display come from the files under `docs/case-study/data/`.

| Page | File | Map library | Data shown |
|---|---|---|---|
| Case study (2D map) | `docs/case-study/index.html` | Leaflet 1.9.4 | Sentinel-2 case study: public observations and observation-derived results |
| Globe view (version 6) | `docs/index6.html`, `docs/v6/app.js` | MapLibre GL JS 5.24.1 | The same case-study files as the 2D map |
| Old dashboard | `docs/index.html`, `docs/app.js` | Leaflet 1.9.4, Chart.js 4.5.1 | Synthetic demonstration only |

## D.1 Case-study map

The page opens on Esri World Imagery. OpenStreetMap is the alternative basemap. A selector switches between the two study areas, Alqueva and Neves-Corvo. For the selected area the page reads `results.json` and `manifest.json` from `docs/case-study/data/<case>/`.

The layer list has six entries, each tagged with its data status:

| Layer | Content | Data status | On at load |
|---|---|---|---|
| after | Sentinel-2 true colour, later date | public observation | no |
| before | Sentinel-2 true colour, earlier date | public observation | no |
| delta | Index difference, continuous | observation-derived result | no |
| change | Candidate change, thresholded, patches of 1 ha or more | observation-derived result | yes |
| patches | Change patches as polygons; a click shows the patch details | observation-derived result | no |
| cos | COS 2025 permanent crops or mines (reference) | public observation | no |

The four raster layers are image overlays. One slider sets their opacity (default 0.85). The side panel has these sections: data status, key numbers, the independent reference (DGT COS), provenance, checks and figures. The provenance section shows the run id, completion time, catalogue URL, input scene ids and the rerun command, all read from `manifest.json`. A fixed note under the panel says that a flag marks where the surface changed, not why.

## D.2 Globe view

`docs/index6.html` draws the same overlays on a 3D globe (MapLibre `globe` projection) over Esri World Imagery. Four buttons move the camera: Globe, Portugal, Study area and Replay fly-in. When the browser asks for reduced motion, the camera jumps instead of flying. The panel repeats the key numbers from `results.json` and adds a "How sure are we?" section read from `robustness.json`. A "Map in words" paragraph describes the current view for screen-reader users. The corner readout (sensor, dates, latitude/longitude, zoom, pitch) is labelled "camera readout, not data". The coordinate formatter is reused from God's Eye View (MIT licence); sources and licences are listed in `docs/v6/SOURCES.md`.

## D.3 Old dashboard (synthetic demonstration)

`docs/index.html` is the earlier demonstrator. A banner states that all figures on the page are demo data, not results. Nothing on this page is evidence for the thesis. Its interface elements are:

- **Basemap.** Esri World Imagery by default; CartoDB Dark Matter is the alternative and is also used for the minimap. A heat-map layer (`leaflet.heat`) can be toggled.
- **Markers.** Leaflet `divIcon` markers with a pulsing ring (CSS animation `markerPulse` in `docs/index.css`).
- **Split slider.** Two `<canvas>` elements are stacked. The upper one is cropped with `clip-path: inset(0 0 0 <x>px)` as the handle moves, so the left side shows one tile and the right side the other.
- **Radar chart.** A Chart.js radar chart with four axes: NDVI, NDWI, BSI and SWIR1. It compares the selected demo record with a demo baseline.
