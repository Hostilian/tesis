"""Time the offline soil analysis at larger sample counts.

Builds synthetic image packs by copying the real image windows of an existing
pack under new sample ids, with invented coordinates in the Alentejo and
invented lab values. The numbers it produces say how long each step takes and
how much space it needs; they say nothing about soil (synthetic demonstration).

    python linux/benchmark_soil.py --pack soil_pack --sizes 1000 5000 10000

Writes out/benchmark-<time>.json with the machine, the command and per-step
seconds, peak memory (if psutil is installed) and pack bytes.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
CLI = [sys.executable, str(REPO / "pipeline" / "run_soil_link.py")]


def build_pack(src: Path, dst: Path, n: int, rng: np.random.Generator) -> dict:
    """Copy the real windows of ``src`` to ``n`` synthetic samples in ``dst``."""
    real = sorted(p for p in (src / "cache").iterdir() if p.is_dir())
    if not real:
        raise SystemExit(f"no cached windows in {src}/cache")
    if dst.exists():
        shutil.rmtree(dst)
    (dst / "cache").mkdir(parents=True)
    lat = rng.uniform(37.5, 38.5, n)
    lon = rng.uniform(-8.5, -7.3, n)
    rows, terrain = [], []
    for i in range(n):
        sid = f"B{i:06d}"
        shutil.copytree(real[i % len(real)], dst / "cache" / sid)
        rows.append(
            {
                "sample_id": sid,
                "lat": f"{lat[i]:.5f}",
                "lon": f"{lon[i]:.5f}",
                "date": "2025-10-15",
                "organic_carbon_pct": f"{rng.uniform(0.4, 2.0):.2f}",
                "clay_pct": f"{rng.uniform(10, 40):.1f}",
            }
        )
        terrain.append(
            {
                "sample_id": sid,
                "elevation_m": f"{rng.uniform(100, 300):.1f}",
                "slope_deg": f"{rng.uniform(0, 8):.2f}",
            }
        )
    for name, data in (("lab.csv", rows), ("terrain.csv", terrain)):
        with open(dst / name, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, list(data[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(data)
    files = list((dst / "cache").rglob("*.npz"))
    return {
        "samples": n,
        "windows": len(files),
        "pack_bytes": sum(f.stat().st_size for f in files),
    }


def timed(cmd: list[str], log: Path) -> dict:
    """Run one CLI step; return seconds, exit code and peak memory if measurable."""
    try:
        import psutil  # optional
    except ImportError:
        psutil = None
    t0 = time.perf_counter()
    with open(log, "w", encoding="utf-8") as fh:
        p = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=REPO)
        peak = 0
        while p.poll() is None:
            if psutil:
                try:
                    pr = psutil.Process(p.pid)
                    rss = pr.memory_info().rss + sum(
                        c.memory_info().rss for c in pr.children(recursive=True)
                    )
                    peak = max(peak, rss)
                except psutil.Error:
                    pass
            time.sleep(0.2)
    return {
        "seconds": round(time.perf_counter() - t0, 1),
        "exit_code": p.returncode,
        "peak_memory_mb": round(peak / 2**20) if psutil else None,
        "command": " ".join(str(c) for c in cmd[1:]),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pack", default="soil_pack", help="real pack to copy from")
    ap.add_argument("--sizes", type=int, nargs="+", default=[1000, 5000, 10000])
    ap.add_argument("--permutations", type=int, default=199)
    ap.add_argument(
        "--workers", type=int, default=os.cpu_count() or 1,
        help="processes for the statistical test",
    )  # fmt: skip
    ap.add_argument("--work", default="out/benchmark_work")
    ap.add_argument("--keep", action="store_true", help="keep the synthetic packs")
    args = ap.parse_args()

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    report = {
        "data_status": "synthetic_demonstration",
        "note": "Timing only. Real image windows copied to invented sample "
        "locations with invented lab values; nothing here is about soil.",
        "command": " ".join([Path(sys.executable).name, *sys.argv]),
        "machine": {
            "system": platform.platform(),
            "processor": platform.processor(),
            "cores": os.cpu_count(),
            "python": platform.python_version(),
        },
        "evaluate_workers": args.workers,
        "permutations": args.permutations,
        "runs": [],
    }
    try:
        import psutil

        report["machine"]["memory_gb"] = round(psutil.virtual_memory().total / 2**30, 1)
    except ImportError:
        pass
    rng = np.random.default_rng(0)
    work = REPO / args.work
    for n in args.sizes:
        pack = work / f"pack_{n}"
        t0 = time.perf_counter()
        run = build_pack(REPO / args.pack, pack, n, rng)
        run["build_seconds"] = round(time.perf_counter() - t0, 1)
        lab, feats = pack / "lab.csv", pack / "features.csv"
        steps = {
            "features": [
                *CLI, "features", "--samples", str(lab), "--out", str(feats),
                "--offline-pack", str(pack),
            ],
            "bare_soil_share": [
                *CLI, "availability", "--cache-dir", str(pack / "cache"),
                "--features", str(feats), "--out", str(pack / "share.json"),
            ],
            "evaluate": [
                *CLI, "evaluate", "--samples", str(lab), "--features", str(feats),
                "--out", str(pack / "report.json"),
                "--permutations", str(args.permutations),
                "--workers", str(args.workers),
            ],
        }  # fmt: skip
        run["steps"] = {}
        for name, cmd in steps.items():
            r = timed(cmd, pack / f"{name}.log")
            run["steps"][name] = r
            print(f"n={n} {name}: {r['seconds']} s, exit {r['exit_code']}", flush=True)
            if r["exit_code"]:
                break
        report["runs"].append(run)
        if not args.keep:
            shutil.rmtree(pack / "cache", ignore_errors=True)
    out = REPO / "out" / f"benchmark-{stamp}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(out)
    return (
        0
        if all(s["exit_code"] == 0 for r in report["runs"] for s in r["steps"].values())
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())
