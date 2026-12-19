"""Check that the public case-study files match their run manifests.

For every case listed in docs/case-study/data/index.json:
- manifest.json, results.json and index.json name the same run id;
- the manifest status is "ok";
- every file listed under manifest "outputs" exists and its SHA-256 equals the
  hash recorded at run time (so nothing was edited after the run);
- the manifest holds no signed URLs or tokens.

Standard library only, no network. Exit code 0 = all match; 1 = any mismatch.

Usage (repository root):  python linux/check_manifests.py
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PUBLIC = REPO / "docs" / "case-study" / "data"
SECRET_MARKERS = ("X-Amz-Signature", "token=", "sig=", "Authorization")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_case(case_id: str, index_entry: dict) -> list[str]:
    pub = PUBLIC / case_id
    problems: list[str] = []
    manifest_text = (pub / "manifest.json").read_text(encoding="utf-8")
    manifest = json.loads(manifest_text)
    results = json.loads((pub / "results.json").read_text(encoding="utf-8"))
    ids = {manifest.get("run_id"), results.get("run_id"), index_entry.get("run_id")}
    if len(ids) != 1:
        problems.append(f"run ids differ: {sorted(map(str, ids))}")
    if manifest.get("status") != "ok":
        problems.append(f"manifest status is {manifest.get('status')!r}")
    outputs = manifest.get("outputs") or {}
    if not outputs:
        problems.append("manifest lists no outputs")
    for name, out in sorted(outputs.items()):
        path = REPO / out["path"]
        if not path.is_file():
            problems.append(f"{name}: missing file {out['path']}")
            continue
        got = sha256(path)
        if got != out["sha256"]:
            problems.append(
                f"{name}: {out['path']} sha256 {got[:12]} != manifest {out['sha256'][:12]}"
            )
    for marker in SECRET_MARKERS:
        if marker in manifest_text:
            problems.append(f"manifest contains {marker!r}")
    print(
        f"{case_id}: run {manifest.get('run_id')}, {len(outputs)} outputs checked, "
        f"{len(problems)} problems"
    )
    return problems


def main() -> int:
    index = json.loads((PUBLIC / "index.json").read_text(encoding="utf-8"))
    cases = index.get("cases") or {}
    if not cases:
        print("index.json lists no cases")
        return 1
    problems = []
    for case_id, entry in sorted(cases.items()):
        problems += [f"{case_id}: {p}" for p in check_case(case_id, entry)]
    for p in problems:
        print("MISMATCH", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
