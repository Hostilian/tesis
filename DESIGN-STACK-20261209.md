# Design stack extension — 2026-12-09

Scope: improve the existing V7 and related public research pages, not replace the validated scientific engine. Root and index7 remain identical. No new scientific claims, private records, credentials, or billable services.

## Upstream inventory and local receipts

| Tool | Source and pin | License | Result |
| --- | --- | --- | --- |
| Hallmark | https://github.com/Nutlope/hallmark @ 04977e15f3dfd6ee4b74c887dac3eb52665d6c92 | MIT | Skill installed for Codex/Claude; static sloplint applied |
| Astryx | https://github.com/meta/astryx @ e407c338a2e104f97dc08e6f23079107d556e23c; npm core/theme-neutral 0.7.21 | MIT | Separate React 19.2 / StyleX 0.19.0 smoke environment; Button server-render passed |
| Hairline | https://github.com/lucasmarkes/hairline @ 034f4bf9902c6adcf3cf39d82f85e6010cb4e094 | MIT | Create/adopt skills installed; terrain example built and static validator passed |
| 21st.dev | https://github.com/21st-dev/magic-mcp @ 4c9de1cef4d47d37a5a5a02880c93e4a8c3b0847 | ISC (client repository) | Official endpoint configured; unauthenticated initialization HTTP 401; component licenses separate |
| Unslop | https://github.com/heydamir/unslop @ 8091f22aaf303843caf45528541f746b4767e3de | CC BY 4.0, Damir Sokolovsky | Skill installed; guidance applied incrementally, not a certified nine-pass completion |

Keep existing Taste, Emil, Impeccable, Figma and Playwright workflow (DESIGN-V7.md). No automated third-party hooks enabled. No provider keys stored. Source checkout versions may be ahead of registry packages; do not install with forced peer resolution. Astryx isolated npm installation used --ignore-scripts; 0.7.22 was not published. Do not migrate vanilla maps just for design.

## Verification

- Hallmark static: 124 fails / 5 reflex / 10 warnings before, 12 fails / 5 reflex / 9 warnings after. Command: node PATH_TO_HALLMARK/scripts/sloplint.mjs docs/index7.html docs/v7.css docs/research-ui.css --scope app --json (baseline omitted new stylesheet). Nonzero exit remains intentional evidence, not a pass. Remaining legacy shared index.css rules, stamp, wording, overflow selector and hidden empty state need further review. Keep empty canvas hidden when there is no selection; do not show fake comparisons.
- python scripts/test_v7_browser.py: desktop and mobile, basemap, heatmap, timeline, no overflow/errors, research links passed before final incremental cleanup.
- python scripts/audit_v7_release.py: final desktop/mobile, all six demo spectral modes, compare, downloads, Portugal reset, all 11 WMS tiles and legends, soil selectors and globe case toggles passed. Desktop/mobile screenshots inspected locally.
- Shared design tokens, quieter navigation and headings, accessible canvas descriptions, reduced-motion CSS and consistent research surfaces. No original scientific data files changed.
- Remaining: full Hallmark rendered gates, full Unslop nine-pass review, real Figma reference, Hairline visual/keyboard tests, browser-rendered Astryx component comparison, 21st authentication/entitlement, all existing research validation and external-feed tasks. See TODO T21–T25.

No hosted AI design tools were given private data or charged. This is an incremental design release, not completion of the thesis.
