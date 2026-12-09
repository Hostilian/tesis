# Editorial review — 9 December 2026

## Reviewed tools and boundaries

- blader/humanizer v4.0.0 (MIT, Siqi Chen): source downloaded at a32f24407364c74c812b43c15926d638bee1e072 from https://github.com/blader/humanizer. Reviewed its instructions for concise prose, preservation of facts and voice.
- AIScientists-Dev/academic-humanizer v0.3.3 (MIT): source downloaded at 94b88b23703bed7df507acae7d6d5876209a0cdf from https://github.com/AIScientists-Dev/academic-humanizer. Reviewed its evidence-bound editing rules and explicit prohibition on evading AI-use disclosure.
- Existing plain-language skill retained. Installed original project-scoped academic-editorial-review skill in local Claude and Codex skill folders; the upstream source copies are references, not unmodified activated skills.
- Guillaume Meyer's watermark-removal project was identified but not installed, executed or added as an evasion objective. Anthropic documents watermarking for supported models, not universally for every output: https://platform.claude.com/docs/en/build-with-claude/text-watermark. Preserve provenance and required disclosure. No detector tests or score claims.

## Thesis scope and verification

Existing thesis/tools/slop_check.py returned 0 flags in Chapter 2 and 0 across all 14 Markdown chapter/appendix files before editing. This is a limited style check, not evidence of authorship or scientific validity. Read Chapter 2, including its citations and existing AI-use notices. Its opening repeated the same transition; a bounded permitted wording edit removes repetition and keeps the chapter outline. Explicit dated AI-use note added. Citation IDs, all numeric tokens in visible text and the generated reference list must match before and after the edit. Results, discussion, conclusions and other restricted text are unchanged.

Questions for author review: source support for the literature-gap generalization in 2.9; evidence strength of the candidate-change wording in 2.3; consistency of sensor/revisit assumptions and radar scope with current experiments. These are review questions, not established errors. No new sources or empirical claims were added, and citations were not independently revalidated in this pass. The LaTeX/PDF copies were not regenerated; reconcile them only after author review and required AI-use declaration.

## Future review
Use plain-language and academic-editorial-review for authorized text. Check actual meaning and evidence, not detection scores. Company content remains private, with existing no-send and production authorization boundaries. Scheduled project reviews are read-only and do not rewrite any document automatically.
