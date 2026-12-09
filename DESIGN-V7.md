# V7 design and release gate

V7 is an incremental redesign of the V6 thesis workspace, not a replacement of its scientific engine. The original pages remain available. The map opens on the public Alentejo observation window with satellite imagery selected; the global demonstration remains available through All Areas.

## Visual direction
Use a restrained geospatial research interface: compact navigation, readable system typography, neutral charcoal surfaces, teal for active controls and amber for warnings. Prioritize maps and evidence over decorative motion. Keep source attribution visible, keyboard focus clear, and support reduced motion. Do not copy proprietary reference designs.

Reference products: https://browser.dataspace.copernicus.eu/, https://worldview.earthdata.nasa.gov/, https://kepler.gl/. Design references, not data sources.

## Toolchain
Upstream design skills checked out separately on the authorized laptop:
- https://github.com/Leonxlnx/taste-skill at 952435f63acece7d2fcb4b4d3c1786c1c43603e0
- https://github.com/emilkowalski/skills at 1251a9da920a3bb161f5210fa812c0d5e3405712
- https://github.com/pbakaus/impeccable at 446a8aa66ce04ca9cfc5290c8b6352507cb57942

Reference material is read locally; third-party hooks and downloaded executables are not enabled automatically. Project MCP configuration includes Playwright and Figma's official remote endpoint. Figma sign-in and an actual design file are separate requirements.

## Release gate
Run from the repository root: python scripts/test_v7_browser.py (Python Playwright and Chrome required). Inspect desktop/mobile screenshots, keyboard focus, default basemap, switching, heatmap, timeline, console errors, research destinations and overflow. Never call HTTP 200 proof of a functioning remote scientific layer. Keep external tiles and data-source availability separate from local UI tests. Preserve V6 and scientific data files; never invent metrics or validation. Verify deployed V7 after merging and inspect the Pages deployment run.

## Evidence scope
V7 adds presentation and navigation only. No scientific result, model implementation or case-study manifest is changed. The inherited demonstration markers are synthetic and the Portugal case-study map is separate. Follow AGENTS.md and the supervisor's AI-use rules.

See [design stack extension](DESIGN-STACK-20261209.md) for Hallmark, Astryx, Hairline, 21st.dev and Unslop receipts and ongoing tasks.
