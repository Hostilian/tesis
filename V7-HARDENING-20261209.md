# V7 follow-up release audit — 2026-12-09

## Changes
- Put the observed Portugal change study first in the main navigation call to action; keep the satellite demo separate and available.
- Add direct API/research catalogue links and globe return navigation.
- Replace a single fixed WorldCover tile with a mainland Portugal STAC mosaic. The registration request and a sampled tile returned HTTP 200; browser source status subsequently reported on.
- World-layer statuses now distinguish loading, loaded, unavailable and off; pending responses cannot re-enable a disabled layer. Escape external popup properties. Update cache version.
- Preserve all scientific data, case study results and earlier website versions.

## Verification
- python scripts/test_v7_browser.py: desktop and mobile, default satellite basemap, switching, heatmap, timeline, no overflow or page errors, six destination pages.
- python scripts/audit_v7_release.py: 11 WMS map responses and 11 legends decoded successfully (nine SoilGrids predictions and two DGT land-use references). Both observed Portugal study areas and their layer toggles, all six synthetic spectral modes, demo region selection, comparison, downloads, Portugal reset and desktop/mobile UI passed.
- python scripts/audit_v7_context.py: local links on eight research pages; 19 context toggles; disable/re-enable race checks; no uncaught JavaScript errors. External provider statuses on final run: 13 on, four loading (MODIS, hillshade, two Sentinel-1 dates), two unavailable (CelesTrak EO satellite request timed out; OpenSky aircraft request failed). CelesTrak EO worked in the earlier run, so availability is variable. A loaded source is not proof of global coverage, scientific accuracy or real-time freshness.
- WorldCover mosaic is geographically limited; zoom in to see terrain/radar overlays. Do not mark external unavailable feeds as working or substitute synthetic imagery for real observations.

## Open items
- Figma authentication and a real design reference remain outstanding.
- External context feed availability and geographic coverage require continued testing; OpenSky may require provider authentication or a supported integration. No credentials were embedded.
- The research validation gaps remain independent of UI quality. No new scientific results were claimed.
