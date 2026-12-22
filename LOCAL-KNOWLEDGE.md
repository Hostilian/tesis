# Local knowledge system — 9 December 2026

## Scope and implementation
A local-first research/operations knowledge layer, separate from the public website and production farm systems. Reuse the repository as the authoritative source of documents; do not copy private archives into Git. The pilot uses Python's SQLite FTS5 (in-memory, literal phrase search) and Cytoscape.js 3.35.1 (MIT, npm package installed locally with lifecycle scripts disabled). Browser viewer is generated into a new directory outside the repository. No server, credentials, background collection, external requests or model API calls. The graph contains selected document titles and relative paths and explicit Markdown links only, not inferred relationships or raw document bodies. All selected text is indexed in memory for CLI search; search returns title/path, not body. The regex is a deliberately bounded Markdown link reader, not a full parser. Unlisted links and external URLs are excluded. Review the allowlist before extending; generated private graph files and screenshots stay local.

## Reuse first
- Obsidian graph and local Markdown vault: https://obsidian.md/help/plugins/graph. Evaluate locally before creating a custom note editor. Community local REST API/MCP: https://github.com/coddingtonbear/obsidian-local-rest-api. Not installed or authorized; if needed, review permissions and restrict to project-scoped read-only access.
- SQLite FTS5: https://www.sqlite.org/fts5.html; installed Python environment supports it. Cytoscape.js: https://js.cytoscape.org/; pinned package tested and license copied into local output.
- Tauri 2: https://v2.tauri.app/ — possible cross-platform native application wrapper. Native notification plugin: https://v2.tauri.app/plugin/notification/. Not built or installed. Local OS notifications are distinct from reliable remote push when the desktop is offline; mobile background limits and platform signing/distribution must be tested. No app-store deployment needed for a private prototype, but iOS installation constraints may still apply.
- Syncthing: https://docs.syncthing.net/ — evaluate only for explicitly selected folders, approved devices and encrypted backups. Never share entire vaults, project repositories, secrets or private source data. Sync does not replace backup or eliminate desktop availability requirements.

## Future acceptance gates (not activated)
1. Owner-approved vault boundaries and data classifications; separate thesis, personal, and private company vaults. Local read-only search and graph, then scoped editor with review/undo. No raw chat history ingestion or automatic private-data copying.
2. Native app prototype with explicit permission for notifications; use the existing twice-weekly review and local task list as inputs. Verify mobile/desktop lifecycle, offline behavior, latency, keyboard, touch, backup/restore and accessibility. Do not promise push delivery while offline.
3. Local API only after review: bind loopback by default, deny by default, scoped short-lived credentials, schema validation, audit log, no arbitrary file access or automatic writes. AI integrations must require approval for changes. No credentials in Git, no listening service or port forwarding in this pilot.
4. Any cross-device or friend federation is a separate opt-in project, with per-person identities, explicitly approved public/sanitized exports, revocation and no implicit trust. Never expose company, academic-private, personal or credential data. No peer accounts, shared API or outward messaging authorized.
5. Keep existing project backlogs and evidence authority. No claim that a graph link establishes causation, data validity or scientific proof. Use open-source components before building custom alternatives.

Keep public website V7 and all existing scientific map tools unchanged. The pilot is not published to GitHub Pages.

## Reproduce the pilot
From the relevant repository root, using Python 3.12 and Chrome with existing Python Playwright:

```sh
python -B scripts/local_knowledge.py --self-test
python -B scripts/local_knowledge.py --query satellite
python -B scripts/local_knowledge.py --out PATH_OUTSIDE_GIT --cytoscape-dir PATH_TO_PINNED_NODE_MODULE
python -B scripts/audit_local_knowledge.py PATH_OUTSIDE_GIT
```

Install the pinned npm library in a separate local scratch directory with `npm install --ignore-scripts --no-audit --no-fund --save-exact cytoscape@3.35.1`. No global installation or production dependency is needed. The viewer path must be new; open its index.html in Chrome. Source allowlist: `scripts/local_knowledge_sources.json`.

Actual local receipt: 16 selected documents, 25 explicit links. Synthetic self-test passed (allowlist, link graph, FTS); desktop 1440x1000 and mobile 390x844 graph rendering, keyboard selection, title/path filtering, viewport width, zero remote requests and zero page errors passed. This is a bounded proof of concept, not a full personal app or independent security certification.

## Obsidian-compatible navigation vault

The next local pilot creates metadata-only Markdown notes and wiki backlinks, a Home note, and a SHA-256 manifest. The note filenames include the source stem and a stable hash; the manifest records the source revision and hashes. The original source documents are still authoritative. No raw document bodies are copied, no new server or sync is enabled, and output remains outside any Git repository. The local browser graph and FTS search remain available.

```sh
python -B scripts/knowledge_vault.py --self-test
python -B scripts/knowledge_vault.py --out PATH_TO_NEW_LOCAL_VAULT
python -B scripts/knowledge_vault.py --verify PATH_TO_LOCAL_VAULT
```

Open the output directory as a vault in Obsidian if installed, or read Home.md in a local Markdown editor. The generated wiki links support navigation in compatible editors. The current laptop did not have Obsidian in the two standard checked paths; native Obsidian rendering is not verified. The synthetic self-test checks directed backlinks, omission of raw text, escaped titles, source changes, modified notes, and refusal to overwrite or write inside the project. Verify against the same source revision; refresh into a new directory after changes. This is snapshot integrity checking, not encrypted backup, authenticated sync, or digital signing. Do not treat generated notes as an editing workflow; no automatic changes to source records.
