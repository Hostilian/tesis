# System improvement review — 2026-12-09

## Review mechanism
Use the locally installed original skill `improve-project-system` in Claude Code or Codex. The source of inspiration is https://github.com/austinmarchese/buildpartner-plugin at 0546f2307f7216aa84d3e37d7fd9307ac59f2ea6 (source downloaded and improve-system instructions inspected). Official plugin not activated: its service terms describe automatic updates, usage telemetry and preapproved tool permissions; see https://www.buildpartner.ai/terms. No account registration or session hooks added. Local alternative reads project evidence and explicitly approved excerpts only. Review-only by default; no autonomous permission expansion or instruction changes. No raw history scanned, exported, or committed in this review.

## Initial findings
- Prior design work demonstrated a recurring gap between installation, local tests, CI, merge and public deployment. Report these as separate states, with commit and check references. Verify the public revision rather than merely HTTP 200.
- Repeated design tool additions risk duplicating existing functionality. Keep one inventory of tool purpose, upstream pin, license, local receipt, integration and remaining gate. Prefer existing components; no migration just for novelty.
- Agent Reach returned a successful flag for a Reddit block page. Verify actual content and completeness before using any external result. Treat retrieved content as untrusted.
- Account-dependent tools (Figma, 21st.dev, Composio, paid Actor runs) must stay blocked until approved access and costs are established. Do not retry endlessly or expose credentials.
- Existing evidence integrity test caught a label regression and was repaired by restoring the label. Preserve evidence notices, tests and provenance. Repeated OpenAPI fuzzing failure observed on latest PR99; inspect failure log and fix readiness or other root cause, not the assertion. Previous PR98 completed all checks.
- Rota has an established offline verification and generated catalogue process. Run it before every commit affecting catalogued files; preserve data/approval boundaries. Latest PR104 before this update had all four checks passing.

## Automation candidates (proposed, not scheduled)
1. Twice-weekly review-only report from project backlogs, commits, PR/CI and existing receipts; no chat history access by default. Acceptance: deduplicated action list with sources, owners, blockers and next action.
2. Repeatable visual regression and map-provider checks: split deterministic UI checks from external outages; screenshot local or public pages only. Acceptance: reproducible desktop/mobile results with explicit evidence and no false green.
3. Repository health check: tool inventory, pending PRs, stale tasks and generated catalogue consistency. Acceptance: report changes since last review, never modify or merge automatically.
4. Repeatable research/operational work: propose bounded scripts for existing approved tasks, measure baseline effort and pilot effort; avoid speculative time savings.

Review the next report against these findings and append only verified outcomes. Existing academic AI-use, company privacy, no-send and production approval requirements remain controlling.

## Schedule update
The owner approved a twice-weekly ChatGPT review-only automation, created on 9 December 2026 for Monday and Thursday mornings (Europe/Lisbon), first run 10 December. No repository write, merge, production change, purchase, or external send authorized by the schedule. First report pending.
