# Thesis — living completion backlog

Updated 2026-12-09. Start here for every continuation. Do not mark an item done without a commit, test receipt or source evidence. Preserve the formal assignment and supervisor approval boundaries in AGENTS.md. This register supplements, not replaces, [research backlog](research/RESEARCH_QUERY_BACKLOG_2026-11-23.md), [validation gaps](THESIS_VALIDATION_GAPS.md), [design standard](DESIGN-V7.md) and [release audit](V7-HARDENING-20261209.md).

## P0 — release and integrity
- [x] T01 V7 is the public root; preserve V2–V6 and satellite default. Check root and index7 parity on every change.
- [ ] T02 Fix OpenAPI fuzzing CI startup failure (PR96 connection refused); repeat and retain logs. Never waive failed checks.
- [ ] T03 Add repeatable Playwright CI for desktop/mobile, links, map controls, empty/error states, keyboard, downloads and version parity; retain screenshots, split provider outages from deterministic tests.
- [ ] T04 Audit every map provider with dated source, license, extent, zoom, date, unit, native resolution, sample tile and fallback. 11 WMS probes passed; context run 13 on/4 loading/2 unavailable. Retest MODIS, terrain, both radar dates, OpenSky and CelesTrak individually. No mock replacement.
- [ ] T05 Audit accessibility (WCAG 2.2 AA target), contrast, focus, tables, zoom, reduced motion, mobile touch; test low-bandwidth and slow devices.
- [ ] T06 Unify dashboard, globe, soil, evidence and case-study visual language; remove needless panels, uppercase jargon, decorative icons, duplicate navigation, false live telemetry; preserve multi-model functionality and explicit demo labels.
- [ ] T07 Establish reviewed reusable design skill workflow (Taste, Emil, Impeccable), authenticate Figma only with owner access, use real design reference, version upstream/license, no unreviewed hooks.
- [ ] T08 Add map catalogue/compilation: searchable layer registry and source links, grouped observed/context/synthetic layers, legend, units, date, resolution, availability, provenance, independent map checks and graceful fallback.

## P1 — research and reproducibility
- [ ] T09 Confirm registered thesis question and scope with supervisor; retain three proposed questions until approved. Record AI-use permissions; no AI-authored results/discussion/conclusions.
- [ ] T10 Reproduce Portuguese Sentinel-2 Alqueva NDVI and Neves-Corvo BSI cases with hashed inputs, masks, dates, sensitivity, control pairs and DGT COS agreement; report uncertainty, not causal inference.
- [ ] T11 Compare transparent baselines, Isolation Forest and alternatives on independent spatial/temporal splits; report null results, leakage controls and calibration; never reuse untraceable F1/r figures.
- [ ] T12 Evaluate orchard-scale limitations, leaf nitrogen, red-edge, soil carbon/moisture/salinity and canopy cover against appropriate ground data; distinguish public observation, modeled prediction, interpretation and synthetic demonstration.
- [ ] T13 Assess Sentinel-1/2, Landsat, EnMAP/PRISMA and open aerial/drone sources, licenses, STAC/API access, coverage, native GSD, cloud/mask and registration; super-resolution must not invent measured detail. Compare bicubic and licensed upstream methods with held-out aerial data.
- [ ] T14 Document five research programmes A–E, ranked soil tracks, literature DOI validation, sensitivity and independent review; choose defensible primary endpoint and stop conditions.
- [ ] T15 Connect coursework artifacts where relevant: Web interface, Software Methods requirements/UML/tests, Statistics evaluation, Data reproducibility, HCI usability. Do not expose private course submissions.
- [ ] T16 Maintain reproducible pipeline, API contract, Docker/CLI, documentation, figures and evidence packs; rerun tests and record exact commands and limitations.
- [ ] T17 Complete supervisor-facing thesis materials, chapter map, bibliography and presentation; student writes restricted chapters and confirms institutional requirements.

## P2 — cross-project continuity
- [ ] T18 Evaluate private farm sensor/drone/aerial/soil integration as a separate R&D pathway only; public thesis uses public or explicitly cleared aggregated evidence. No company geometry, records, credentials or private links published.
- [ ] T19 Reuse maintained open-source components before custom development; pin versions/licenses, review security and verify locally.
- [ ] T20 Keep this list, research backlog, validation gaps and release records synchronized. Each session: inspect main/branches, choose P0 tasks, record scope, result, blocker, next action, test and commit. Never claim planned work completed.

## Design stack extension (9 December)
- [ ] T21 Hallmark: run rendered gates on each supported page and remediate inherited failures incrementally. Static: 124 to 12 fails; 5 reflex and 9 warnings remain; preserve controls and data labels.
- [ ] T22 Astryx (MIT, React 19/StyleX beta): isolated 0.7.21 Button render passed; finish browser/keyboard prototype; adopt only if it improves accessibility and does not require replacing working vanilla maps.
- [ ] T23 Hairline (MIT): upstream terrain demo built and statically validated; use only for meaningful optional explainers, with pointer/keyboard/reduced-motion tests. No decorative animation in scientific maps.
- [ ] T24 21st.dev MCP: endpoint configured; unauthenticated request returned 401. Owner OAuth/API entitlement required. Use only public/non-sensitive queries and verified component licenses; no paid generation.
- [ ] T25 Unslop: repeat nine-pass review on dashboard, soil, globe, evidence, cases and research catalogue; finish before/after screenshots, all remaining Hallmark findings and visual consistency.

Tool pins, execution receipts and remaining gates: [DESIGN-STACK-20261209.md](DESIGN-STACK-20261209.md).

## Research, editorial and motion extension
- [ ] T26 Agent Reach 1.6.1 installed; GitHub and YouTube read passed. Reddit block page falsely reports success; X and optional channels unverified. Validate source content and access; no circumvention.
- [ ] T27 Plain-language skill installed. Apply permitted interface/documentation editorial review, preserve scientific claims and citations, follow academic AI restrictions and disclosure.
- [ ] T28 Emil animation skills installed; Motion 15.0.2 and AutoAnimate 0.11.0 imports passed in isolation. Test purposeful interactions, reduced motion and keyboard before production adoption; preserve satellite-first UI.
- [ ] T29 Retest full CI after restoring the required research demonstrator notice (PR98 previous matrix failed one evidence test).

See [research, writing and motion workflow](RESEARCH-WRITING-MOTION.md).

## Design references and interface review
- [ ] T30 Adopt the project-specific [DESIGN.md](DESIGN.md); consult Awesome DESIGN.md locally and verify individual reference terms. Finish a full reference comparison with a rights-cleared screenshot.
- [ ] T31 Apply Vercel Web Interface Guidelines to active surfaces. First pass: decorative icons and heatmap accessible name; complete keyboard, screen-reader, contrast, zoom, touch, forms, performance and state review.
- [ ] T32 Playwright CLI 0.1.25 installed and live V7 desktop/mobile screenshots captured. Integrate reproducible visual audit and CI, retaining the existing scientific regression suite.
- [ ] T33 Use original local reference-to-code skill. Older upstream Image to Code skill absent at current Taste pin; do not claim installed. Locate an explicitly licensed historical release if needed. Do not copy proprietary assets.
See [reference audit](DESIGN-REFERENCE-AUDIT.md).

## Hosted research and app integrations (9 December)
- [ ] T34 Apify: restricted anonymous discovery endpoint configured; MCP initialize and tools/list returned HTTP 200 (server 0.23.5, four metadata tools). Review Actor input, license, privacy, access rules, price and explicit spend caps before any execution. No Actor run or purchase authorized. Prefer existing Agent Reach, official APIs and local open-source retrieval; treat social sources as leads, not scientific evidence.
- [ ] T35 Composio: official endpoint https://connect.composio.dev/mcp returned HTTP 401 without authentication. Owner OAuth and explicit least-privilege app approval required; leave inactive until needed. Existing direct GitHub/Gmail/Drive tools take priority. No messages, production writes, private data export, credentials in Git, or paid subscriptions. Test read-only with public/synthetic data first.
- [ ] T36 If video editing is useful, evaluate local FFmpeg/Kdenlive using owned or licensed footage; Composio is an app gateway, not proof of an automatic video editor. No public uploads without approval.

Sources: https://docs.apify.com/mcp and https://composio.dev/mcp. Advertised free allowances are not unlimited or guaranteed free runs. Local test on 2026-12-09 verified endpoint negotiation, not scraping or connected-app execution.

## System improvement
- [ ] T37 Review project-specific evidence twice weekly with the locally installed improve-project-system skill; see [initial review](SYSTEM-IMPROVEMENT.md). Review-only until approved. No unrestricted session-history access, third-party telemetry hooks, automatic updates or permission expansion.
- [ ] T38 Pilot a deduplicated tool/CI/deployment health report and deterministic visual regression automation. Record evidence, blockers and actual outcomes; review-only schedule approved and active (Mon/Thu morning, Europe/Lisbon); first report pending.
- [ ] T39 Evaluate official BuildPartner only after owner review of service terms and permission scope; upstream source inspected, not activated.

## Editorial review
- [x] T40 Review general and academic humanizer source; install project-scoped academic-editorial-review skill; run existing style checks across chapter files. Preserve disclosure and restricted chapters. See [review](EDITORIAL-REVIEW-20261209.md).
- [ ] T41 Author reviews the permitted Chapter 2 wording edit, verifies claims and source citations, updates AI-use declaration and reconciles Markdown/LaTeX/PDF before submission. No automatic edits to results, discussion or conclusions.
- [ ] T42 Continue writing-quality review of engineering documentation and permitted literature prose. No detector-score targeting or provenance stripping. Watermark removal is excluded from academic workflow.

## Apple Design follow-up
- [ ] Apply the installed apple-design skill to remaining active pages (soil, globe, evidence, research catalogue). Review focus, touch, text zoom, reduced motion/transparency, contrast, responsive layout and feedback. Keep map gestures native; no decorative motion. First V7 CSS pass recorded in DESIGN.md. Complete real-user and slow-device review; no claim of full accessibility compliance.

## Local-first knowledge system
- [x] Pilot: selected document graph and SQLite FTS5 search, local Cytoscape viewer; synthetic and desktop/mobile browser checks passed. See [local knowledge plan](LOCAL-KNOWLEDGE.md).
- [ ] Evaluate local Obsidian vault / Tauri private application, mobile and desktop notification behavior, local encrypted backup and approved write/undo workflow.
- [ ] Design scoped authenticated API for approved AI reads only; local loopback by default, no arbitrary files, no public exposure. No API active.
- [ ] Consider opt-in peer sharing only after separate permission and data-classification review; public/sanitized exports only. No private data federation or raw conversation-history ingestion.

## Knowledge vault follow-up
- [x] Implement metadata-only Markdown/wiki-link vault generator, source hash manifest and synthetic integrity checks, with output outside Git. See the local knowledge plan.
- [ ] Verify native Obsidian graph rendering and usability once installed by the owner; then evaluate an approved local editing workflow, notification prototype, backup/restore and scoped API. No cross-vault or peer synchronization activated.
