@AGENTS.md

## Claude-specific notes

- For anything a person will read, load the `thesis-plain-english` skill (`.claude/skills/thesis-plain-english/SKILL.md`).
- `.venv` uses Python 3.12.5. `black` refuses to run on that version, so format with black 24.10.0 under another Python (CI runs `black --check pipeline/src/ pipeline/run_pipeline.py`).
- `pytest` may hit a locked temp folder on this machine. Use `--basetemp` with a folder under `%TEMP%`.
- Windows writes CRLF by default. Write any file whose bytes are hashed with explicit `\n` endings.

## Token budget

- Search before reading: use Grep/`rg` and read only the lines you need (`offset`/`limit`). Never read a whole file over ~500 lines.
- Images, PDFs, GeoJSON, rasters and LaTeX build files are blocked in `.claude/settings.json`. Read numbers from the JSON files under `docs/case-study/data/` with a short Python one-liner that prints only the keys you need.
- Progress log: read only the last 60 lines of `docs/thesis_audit/AGENT_PROGRESS.md`. Older entries are in `AGENT_PROGRESS_ARCHIVE.md`; open it only when you need history.
- The facts for the rewrite are in `docs/thesis_audit/REWRITE_KIT_2026-11-30.md` (short). Use it instead of the 200 KB `THESIS_FACT_LISTS_2026-11-27.md`.
- Side sessions and subagents doing mechanical or read-only work: use a Sonnet or Haiku model and low effort.
- Run long commands (pytest, case-study reruns, LaTeX) with `-q`, and print only the tail of their output.
