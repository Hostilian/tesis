# Design reference and interface review — 2026-12-09

## Tools and source pins

- Taste: https://github.com/Leonxlnx/taste-skill at 952435f63acece7d2fcb4b4d3c1786c1c43603e0; already installed. No new automatic hook activation.
- Vercel Web Design Guidelines: https://github.com/vercel-labs/agent-skills at 5a37a6329fbad3666c3207392a6a7c0110e92efb. Skill 1.1.0 installed locally for Codex and Claude. Bundled guideline SHA-256 verified as d246b026f4f29b5823a9cc857f9edf3d2507002e055e32040cadeaf3b38e0234; source https://github.com/vercel-labs/web-interface-guidelines at 434b7f91364665f2f733b310ec54809bf8f37937. No redistribution of the skill.
- Awesome DESIGN.md: https://github.com/VoltAgent/awesome-design-md at 7bbe41f49bf73c902d5825b4374976c3be3f3f62; checked out locally. The repository is MIT, but individual references may carry additional terms. Reviewed Linear and GitHub reference metadata and adapted only general principles to the project's original DESIGN.md. No third-party design file copied into this repository.
- Image to Code: older separately named skill absent from the current Taste tree. Original local reference-to-code skill installed in both agent skill folders; not the historical upstream skill. It requires a rights-cleared reference, current component inspection, guideline audit and rendered comparison.
- Microsoft Playwright CLI: https://github.com/microsoft/playwright-cli at 57a222af808cdabefb76413a8f4f10f8562e4ca2, Apache-2.0; npm @playwright/cli 0.1.25 installed with lifecycle scripts disabled and its agent skill installed. Existing Playwright Python and MCP workflow retained.

## Verification scope

Live thesis V7 opened in Chrome via CLI, confirmed body version 7, desktop 1440x1000 and mobile 390x844 screenshots captured, zero page console errors and one warning. One initial CLI eval failed due to shell quoting; simpler version check passed. The previous PR #98 merged after all CI checks passed and its Pages deployment succeeded. Rota V11 snapshot was served through a single-route loopback-only server; desktop/mobile screenshots captured and both width checks passed. Direct file protocol was blocked, so no attempt to disable the restriction. The only observed console error was the local test server's missing favicon. Private screenshots remain local, no upload.

The Vercel guideline pass is a targeted review rather than full certification. The thesis already has a skip link and focus styling; the follow-up adds decorative icon hiding and an explicit heatmap control label. Rota follow-up improves main landmark and heading hierarchy. Full visual comparison to a user-approved reference, rendered accessibility audit, WCAG contrast and performance review remain open. No new scientific measurements, private data, production integrations or dependencies are introduced.

Workflow: choose project DESIGN.md, review current screens and rights-cleared reference, apply incremental changes, run the guideline review and Playwright at desktop/mobile, then all project-specific evidence and release tests. Preserve satellite default, scientific labels, offline behavior, and previous release history. Keep pending tasks in the living backlog.