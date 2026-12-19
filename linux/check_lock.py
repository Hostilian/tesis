"""Check that linux/requirements-linux.hashes.txt agrees with the lock.

Every package in the hash-pinned list must appear in
linux/requirements-linux.lock at the same version and carry at least one
SHA-256 hash, and every direct requirement in linux/requirements-linux.txt must
be in the hash-pinned list at its pinned version. Standard library only.

Exit code 0 = consistent; 1 = at least one mismatch (printed).

Usage (repository root):  python linux/check_lock.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TXT = HERE / "requirements-linux.txt"
LOCK = HERE / "requirements-linux.lock"
HASHES = HERE / "requirements-linux.hashes.txt"


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def read_pins(path: Path) -> dict[str, str]:
    pins: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        spec = line.split(";", 1)[0].rstrip("\\").strip()
        name, sep, version = spec.partition("==")
        if not sep:
            raise SystemExit(f"{path.name}: not pinned with '==': {raw!r}")
        pins[norm(name)] = version.strip()
    return pins


def read_hashed(path: Path) -> dict[str, tuple[str, int]]:
    out: dict[str, tuple[str, int]] = {}
    current = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("--hash=sha256:"):
            if current is None:
                raise SystemExit(f"{path.name}: hash before any package: {raw!r}")
            version, n = out[current]
            out[current] = (version, n + 1)
            continue
        spec = line.split(";", 1)[0].rstrip("\\").strip()
        name, sep, version = spec.partition("==")
        if not sep:
            raise SystemExit(f"{path.name}: not pinned with '==': {raw!r}")
        current = norm(name)
        out[current] = (version.strip(), 0)
    return out


def main() -> int:
    direct = read_pins(TXT)
    lock = read_pins(LOCK)
    hashed = read_hashed(HASHES)
    problems = []
    for name, (version, n_hashes) in sorted(hashed.items()):
        if n_hashes == 0:
            problems.append(f"{name}=={version}: no --hash line")
        if name not in lock:
            problems.append(f"{name}=={version}: not in {LOCK.name}")
        elif lock[name] != version:
            problems.append(
                f"{name}: {HASHES.name} has {version}, {LOCK.name} has {lock[name]}"
            )
    for name, version in sorted(direct.items()):
        if name not in hashed:
            problems.append(f"{name}: direct requirement missing from {HASHES.name}")
        elif hashed[name][0] != version:
            problems.append(
                f"{name}: {TXT.name} pins {version}, {HASHES.name} has {hashed[name][0]}"
            )
    for p in problems:
        print("MISMATCH", p)
    print(
        f"{len(hashed)} hash-pinned packages, {sum(n for _, n in hashed.values())} hashes, "
        f"{len(problems)} mismatches"
    )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
