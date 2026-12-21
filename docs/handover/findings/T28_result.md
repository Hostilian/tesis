# T28: audit of the public case-study page

Files audited at commit 8280ef0 (main, 19 Dec 2026): `docs/case-study/index.html`, `docs/case-study/REPRODUCE.md`, `docs/case-study/USABILITY_TEST.md`.
Checks run 19 Dec 2026, about 23:20–23:50 UTC.

## Summary

- **The page itself has almost no hard-coded numbers.** Everything in Key numbers, Reference, Second sources, Checks and Provenance is read from the JSON files at run time, so it cannot drift from the data. The numbers in USABILITY_TEST.md (2,260 ha, 22.1 %, 372 ha, 327 ha, 0.86 %, the 2025 STAC item) all match the data files.
- **The main problems are text claims that the data don't support.** The date rule in REPRODUCE.md doesn't pick the 2025 scene that was actually used (N-4). It also gives run times that disagree with the manifests (N-3) and leaves out the commands behind half of what the page shows (N-5, N-6). On the page, four sections carry no data-status label at all (B-1 to B-5).
- **Accessibility is mostly good.** axe-core 4.14.1 found only one Leaflet attribution issue. Two real problems turned up by hand: the notes in map popups are almost invisible (1.8:1 contrast, fixed in patch 0002), and keyboard focus is lost when the layer list redraws (A-2, not mechanical).
- **Page weight:** about 1.1 MB on first load, before basemap tiles. 69 % of that is two GeoJSON files for layers that start switched off.
- **Three git-am patches** are in `T28_patches/`. They change one link, one CSS selector and some alt text, and no numbers. Not pushed.

Severity: **H** = wrong or misleading about results or method · **M** = stale, unlabelled or a real barrier · **L** = minor or housekeeping. "Patch" = fixed in `T28_patches/`.

## Findings

### Links

| # | File:line | Sev | Issue | Evidence | Fix |
|---|---|---|---|---|---|
| L-1 | index.html:73 | M | The "3D globe with world layers (version 6)" link goes to `../index6.html`. That page is now the old SBEI v6 dashboard; the globe moved to `index6-globe.html`. | `<title>` of index6.html = "Space-Based Economic Intelligence \| Version 6"; index6-globe.html = "Portugal from orbit … (version 6)"; T17 D-1 | **Patch 0001** |
| L-2 | docs/v6/SOURCES.md:3 | L | Names `docs/index6.html` as the globe page. | same | **Patch 0001** |
| L-3 | index2.html:104, index3.html:177, index4.html:179 (out of scope) | M | The nav links titled "Switch to Version 6 (Portugal from orbit)" also point to `index6.html`. Same goes for `versions.html:54` and the `sw.js:15` cache list. Not patched, because I couldn't tell whether "version 6" there is meant to be the globe or the SBEI dashboard. | grep `index6.html` in docs/ | Decide which page "V6" means, then fix in one go. |
| L-4 | index.html (Provenance) | OK | All 7 STAC item links (both cases) return HTTP 200 from Earth Search. So does the screening item `S2B_29SNC_20240821_0_L2A` in REPRODUCE.md. The Leaflet SRI hashes match the npm leaflet 1.9.4 tarball. The WorldCover tile URL (Planetary Computer) returns 200. | curl, `openssl dgst -sha512` | none |
| L-5 | index.html:9,122,135–151,334; USABILITY:3 | n/a | **Not checked:** the session's network blocks jsdelivr, Esri, OSM, EOX (including whether `s2cloudless-2024` exists), NASA GIBS, sentinel.esa.int and hostilian.github.io. | proxy refusals | Click through once in a normal browser. |
| L-6 | USABILITY_TEST.md:102 | L | The Brooke DOI resolves, but its Crossref record is the CRC Press reissue, pp. **207–212**. The citation gives pp. 189–194, which are the 1996 print pages. | `api.crossref.org/works/10.1201/9781498710411-35` | Cite the print edition without the DOI, or keep the DOI and give pp. 207–212. |

### Numbers and claims vs data files

| # | File:line | Sev | Issue | Evidence | Fix (wording only; no numbers changed) |
|---|---|---|---|---|---|
| N-1 | USABILITY_TEST.md:30–34 | OK | Answer key matches: T1 2,260 ha / 22.1 % (decrease 372 ha); T3 327 ha, red = `#b2182b` = "BSI increase"; T4 0.86 %; T5 `S2C_29SNC_20250821_0_L2A`. | results.json `change.*`, `web.legend`; manifest `inputs` | none |
| N-2 | USABILITY_TEST.md:26 | M | "runs of 2026-11-26". Both published runs completed on **2026-11-30** (19:45 and 19:54 UTC). 26 Nov is the screening date. | manifest `completed_at`; index.json `run_id` | "runs of 2026-11-30". |
| N-3 | REPRODUCE.md:34 | M | "about 2 minutes each". The manifests record **684 s** (Alqueva) and **464 s** (Neves) on Windows 11. Earlier handover re-runs in this project took about 15 s. | manifest `runtime_seconds`, `platform` | "a few seconds to about 12 minutes, depending on connection and cache". |
| N-4 | REPRODUCE.md:53–56 (also index.json `selection_rationale`) | **H** | The stated date rule doesn't reproduce the published "after" date. Its four criteria are R037, cloud < 1 %, baseline 05.xx on both dates, closest to mid-August. They pick **S2A_29SNC_20250813_0_L2A** (cloud 0.10 %, PB 05.11, R037, 2 days from 15 Aug), not 2025-08-21 (6 days away). The 2018 pick does work, because 2018-08-13 is PB 02.08. An unstated criterion must have decided 2025. My guess is that the after scene had to be the control pair's S2C scene. | T20_data/T20_scene_candidates.csv row 46; T20_result.md | State the real rule. If the S2C/control link was the reason, say so. Don't change the dates. |
| N-5 | index.html:84 | M | "Every number below comes from the run files linked under Provenance and can be rerun with one command." Checks and Second sources read `robustness.json`, `interop_planetary_computer.json`, `independent_check.json` and `extra_checks.json`. None of these are in the Provenance links, and each needs its own command. | index.html:229, 343; `pipeline/run_robustness.py`, `run_interop_check.py`, `verify_independent.py`, `run_extra_checks.py` | "…come from the files linked in each section; the main run is one command (see Provenance)". |
| N-6 | REPRODUCE.md:8, 23–44 | M | Same claim ("Every number on the page comes from results.json and reference_cos.json"). Section 2 has no commands for robustness, interop, independent check, extra checks or sensitivity, yet the page shows all of them. | as N-5 | Add those five commands, with their output files. |
| N-7 | REPRODUCE.md:8 | L | "SHA-256 of each output". `manifest.json` hashes the 10 run outputs only. `reference_cos.json`, `robustness.json`, the interop, independent-check and extra-check files, their figures and the COS GeoJSONs are not in it. | manifest `outputs` keys | "…SHA-256 of each file the run writes". Or say where the others are recorded. |
| N-8 | REPRODUCE.md:18 | L | pyproj, shapely, matplotlib, pillow and requests are unpinned. The manifests record pyproj 3.7.2, matplotlib 3.11.0 and GDAL 3.12.1, on Windows 11. | manifest `environment` | Point to the hashed lock from T22 (`requirements-linux.hashes.txt`) once it's merged. |
| N-9 | index.html:293; REPRODUCE.md:58,75 | OK | "20 days apart" is true for both main control pairs (08-01 → 08-21). The Neves second pair is 23 days, but the page doesn't show it. | results.json `dates`; robustness.json | none |
| N-10 | REPRODUCE.md:79 | L | "water pixels are excluded from the change classes" is right at HEAD. But the control p99 still counts water. If the T18 patch is merged, this line should say water is also left out of the threshold. | T18_result.md | Update only after T18. |
| N-11 | index.html:225 | OK | Every data file the page asks for exists in both case folders. The only 404 is the optional `interop_planetary_computer.json` for Neves, which the page test already allows. | file listing; `OPTIONAL_FILES` in test | none |

### Data-status labels (observation / derived / unverified / synthetic)

| # | Where | Sev | Issue | Fix |
|---|---|---|---|---|
| B-1 | Key numbers (index.html:287–303) | M | Only 2 of up to 11 rows have a badge: Threshold (derived) and May→Aug stable (interpretation). Dates, coverage, control share, increase and decrease areas, patch counts and the centring row have none. | One badge in the caption or heading: "observation-derived unless marked". |
| B-2 | Independent reference (313–325) | M | The COS table and the precision/recall line have no badge. COS categories are a public observation; the agreement figures are derived. | Add both badges. |
| B-3 | Checks (343–359) | M | None of the four items (independent re-computation, second provider, bootstrap, other date pair) is labelled. | Badge each one "derived". |
| B-4 | Figures (339–362) | L | No badges. fig_overview mixes observation panels with derived ones. | Badge in each figcaption. |
| B-5 | Leaflet layer control (135–152) | M | Four basemaps and five overlays carry no status label and no "context only" note on screen. The "context only, not evidence" wording exists only in a code comment. MODIS/VIIRS show **the day before yesterday** (`gibsDay`), and EOX 2024 is neither study year, so either could be mistaken for study imagery. T17 D-3's suggested appendix text says they are "marked not evidence"; at HEAD they are not. | Add "(context, not evidence)" to the overlay names or a line under Layers. Fix T17 D-3's wording if this isn't done. |
| B-6 | Badge text (129 vs 96) | L | In rows the short form "interpretation" drops the word "unverified". | Use "unverified interpretation" everywhere. |
| B-7 | Data status legend (97) | OK | "synthetic … not used on this page" is true. No synthetic badge is rendered. | none |

### Accessibility (WCAG 2.1 AA basics)

| # | Where | Sev | Issue | Evidence | Fix |
|---|---|---|---|---|---|
| A-1 | Popups (index.html:42) | M | The popup notes "Cause not verified." and "© DGT, CC-BY" are drawn in `#b4c3c6` on white, a contrast of **1.82:1** (WCAG 1.4.3 needs 4.5:1). `research-ui.css` is linked later, and its `.research-surface .muted` has the same specificity, so it overrides the page's own popup rule. | Computed colour in Chromium: rgb(180,195,198) before the patch, rgb(82,96,112) = 6.4:1 after | **Patch 0002** |
| A-2 | Layer list (185–199, 268, 278, 281) | M | `renderLayers` rebuilds the list with `innerHTML` up to three times as the GeoJSONs arrive. A keyboard or screen-reader user sitting on a checkbox loses focus to `<body>` (WCAG 2.4.3). | Playwright: focus on `#ly-change`, delay patches.geojson 2 s, active element becomes `BODY` | Update the rows in place, or restore focus by id after each redraw. Not mechanical, so not patched. |
| A-3 | Leaflet attribution | L | The "Leaflet" link (`#0078a8`) is told apart from the text around it by colour alone, at 2.55:1 (axe `link-in-text-block`, serious). | axe-core 4.14.1 | `.leaflet-control-attribution a{text-decoration:underline}` |
| A-4 | Overlays and figures (251–254, 362) | L | Overlay alt text was generic ("Index difference", "Candidate change"), and figure alt text was the same for both study areas. | source | **Patch 0003**: dated layer labels, legend labels, study-area title |
| A-5 | Figures | L | The alt text repeats the figcaption. Threshold-curve and bootstrap charts have no text summary, although some of their figures are in Checks. | source | Add a one-line takeaway to each caption. |
| A-6 | Alqueva change colours | L | Green `#1a9850` vs orange `#d95f02`: simulated ΔE76 is 21 under protanopia and 39 under deuteranopia, against 100 with normal vision. Weak, but the legend and popups name the class. The Neves red/blue pair is fine (61 and 84). | Machado 2009 simulation | Optional: a blue/orange pair. |
| A-7 | Key numbers table | L | Row labels are `<td>`, not `<th scope="row">`, and there is no header row. | source | Use `<th scope="row">`, styled the same. |
| A-8 | Whole page | OK | axe-core 4.14.1 (wcag2a, wcag2aa, wcag21aa, best-practice) on both cases at 1366 px and 375 px found only A-3. All panel text is 7:1 or better. Skip link, focus ring, reduced motion, `lang`, form labels, `aria-live` summary and the map's text alternative are all present. | `T28_scripts/audit_browser.py` | none |

### Page weight (local server, uncompressed, basemap tiles excluded)

| # | Sev | Finding | Fix |
|---|---|---|---|
| W-1 | M | First load is **1.11 MB in 16 requests** for Alqueva and 1.14 MB for Neves. Leaflet JS+CSS is 162 KB. `patches.geojson` (385 KB) and `reference_cos2025v1.geojson` (380 KB) make up 69 % and load at start, although both layers are off by default. Gzipped they are 75 KB and 84 KB, if the host compresses them. | Fetch each GeoJSON when its checkbox is first ticked. |
| W-2 | L | The lazily loaded figures add **1.96 MB** (Alqueva) and **1.76 MB** (Neves). `fig_overview.png` alone is 1.5 MB / 1.4 MB, as an RGBA PNG of 1210×1155. | Re-export as palette PNG or WebP. That is a regenerated output, so do it through the pipeline, not by hand. |
| W-3 | L | Every fetch uses `cache: "no-cache"`, so switching cases revalidates all files. | Use the default cache; the files are versioned by commit. |
| W-4 | L | `reference_cos2018v4.geojson` (390 KB and 519 KB) is published but never loaded or linked by the page. | Link it under Provenance, or leave it (only the repo size is affected). |

## Patches (`T28_patches/`, base 8280ef0, apply with `git am`)

1. `0001` – globe link → `../index6-globe.html`, plus `docs/v6/SOURCES.md`.
2. `0002` – one CSS selector, so popup notes keep `#526070` (A-1).
3. `0003` – alt text for the four overlays and the figures, built from `results.json` / `index.json` at run time (A-4).

Verification: `git am` applies cleanly on 8280ef0, and also on top of the T24 combined series. `pipeline/tests/test_case_study_page.py` passes for both cases (4 passed, including a copy with all external hosts stubbed, using local Leaflet 1.9.4 from npm). In headless Chromium, popup `.muted` now computes to rgb(82,96,112), and the overlay and figure alt text shows the dates and study area. `test_case_study.py` was not run fully here (scipy missing in this sandbox), but the patches touch no Python or data.

Not done: no numbers or data files were edited, and nothing was pushed. Every M/H text fix above is a wording suggestion for uE.

Scripts: `T28_scripts/audit_browser.py` (axe, page weight, focus test) and `T28_scripts/verify_patches.py`. They serve a local copy with the Leaflet CDN swapped for the npm tarball.
