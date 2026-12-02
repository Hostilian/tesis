"""Run the optional second-source checks and publish one JSON per case.

    python pipeline/run_extra_checks.py [case_id ...]

Writes docs/case-study/data/<case>/extra_checks.json with Landsat, WorldCover,
Copernicus DEM and Sentinel-1 results. Each source is optional: a failed source
is stored as status "unavailable" with its reason, never as a number. The
published Sentinel-2 results are read, never changed.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pipeline.src import (
    dem_check,
    landsat_check,
    s1_check,
    worldcover_check,
)  # noqa: E402

DATA = ROOT / "docs" / "case-study" / "data"
CASES = ("alqueva_olive", "neves_corvo_mine")
S1_WINDOWS = ("2018-08-06/2018-08-30", "2025-08-09/2025-09-02")


def run_case(case: str) -> dict:
    base = DATA / case
    res = json.loads((base / "results.json").read_text(encoding="utf-8"))
    bbox = res["aoi"]["bbox_wgs84"]
    patches = str(base / "patches.geojson")
    return {
        "schema": "extra_checks/1",
        "case_id": case,
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "command": f"python pipeline/run_extra_checks.py {case}",
        "note": "Optional second sources. Context for the Sentinel-2 result, not a validation of it.",
        "sentinel2_reference": {
            "increase_area_ha": res["change"]["increase_area_ha"],
            "decrease_area_ha": res["change"]["decrease_area_ha"],
            "threshold": res["threshold"]["value"],
        },
        "landsat": landsat_check.run_check(
            bbox,
            res["dates"]["before"],
            res["dates"]["after"],
            res["threshold"]["value"],
            index=str(res["index"]).lower(),
        ),
        "worldcover": worldcover_check.run_check(bbox, patches),
        "dem": dem_check.run_check(bbox, patches),
        "sentinel1": s1_check.run_check(bbox, *S1_WINDOWS),
    }


def main(argv: list[str]) -> int:
    for case in argv or CASES:
        out = run_case(case)
        path = DATA / case / "extra_checks.json"
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(out, fh, indent=2)
            fh.write("\n")
        status = {
            k: out[k]["status"] for k in ("landsat", "worldcover", "dem", "sentinel1")
        }
        print(case, status)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
