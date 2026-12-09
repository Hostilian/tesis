---
name: improve-system-local
description: Review aggregate local Claude session patterns for this project and draft reusable skills, checks or automations for human approval.
disable-model-invocation: true
---
# Improve system (local-first)
1. Use the repository rules and scope first. Do not send session histories to any third-party service, copy raw logs into context, or search unrelated project folders.
2. Run the installed local scanner for the current project only: `python ~/.local/share/agent-improvement/review_sessions.py --scope tesis|rota|ventura|life-index` (replace the scope with one value; on Windows use the actual Python path).
3. Read the corresponding local aggregate JSON under ~/.local/share/agent-improvement/reports. Counts are keyword signals, not proof of errors or hours saved. No raw messages are in the report.
4. Compare the signals with current AGENTS.md, CLAUDE.md, existing skills, tests and documented corrections. Propose at most three high-value improvements, ranked by repeat frequency, impact, confidence, privacy and rollback cost.
5. For each proposal draft a minimal SKILL.md, test, or dry-run script in a review-only location. Specify expected input, output, stop conditions, approval gate, rollback and how to measure benefit.
6. Never silently change agent instructions, permissions, credentials, data, production, or send messages; never auto-commit reports or transcripts. User approves applying a change. Do not upload Rota data or use AI to write restricted thesis chapters.
7. Record approved, sanitized decisions in the repo's established governance workflow; test and review the exact diff. A scheduled review only generates aggregate reports.
