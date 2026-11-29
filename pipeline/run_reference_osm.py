"""CLI: OpenStreetMap mine outline as a second reference for a case study.

Commands (run from the repository root):

  # 1. Download mine-related OSM polygons around the case AOI (needs internet).
  #    Writes a small GeoJSON with provenance (query, UTC time, HTTP status,
  #    licence, sha256 of the raw response). A failed download writes a
  #    failure record and exits with code 2.
  python pipeline/run_reference_osm.py fetch pipeline/case_studies/neves_corvo_mine.json \
      --out pipeline/case_studies/reference/neves_corvo_mine_osm_mine.geojson

  # 2. Overlap of the published change flags with the outline (no internet,
  #    no rerun of the case study). Reads docs/case-study/data/<case>/ and,
  #    if given, the local full-resolution rasters of the published run.
  python pipeline/run_reference_osm.py overlap pipeline/case_studies/neves_corvo_mine.json \
      --reference pipeline/case_studies/reference/neves_corvo_mine_osm_mine.geojson \
      --local-run-dir pipeline/data/case_studies/neves_corvo_mine/<run_id> \
      --out out/reference_osm/neves_corvo_mine_overlap.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from pipeline.src import case_study as cs  # noqa: E402
from pipeline.src import reference_cos as rc  # noqa: E402
from pipeline.src import reference_osm as ro  # noqa: E402

PUBLIC_ROOT = REPO / "docs" / "case-study" / "data"
OUTLINES = {
    "osm_mine_site": ("mine_site",),
    "osm_mine_site_plus_related": ("mine_site", "mine_related"),
}


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _git() -> dict[str, Any]:
    def run(*a: str) -> str:
        return subprocess.run(
            ["git", *a], cwd=REPO, capture_output=True, text=True, check=False
        ).stdout.strip()

    return {
        "commit": run("rev-parse", "HEAD"),
        "dirty": bool(run("status", "--porcelain")),
    }


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(p: Path) -> str:
    try:
        return p.resolve().relative_to(REPO).as_posix()
    except ValueError:
        return str(p)


def cmd_fetch(args: argparse.Namespace) -> int:
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    w, s, e, n = cfg["bbox"]
    m = args.margin_deg
    qbox = [round(v, 6) for v in (w - m, s - m, e + m, n + m)]
    query = ro.build_query(qbox)
    command = "python pipeline/run_reference_osm.py " + " ".join(sys.argv[1:])
    res = ro.fetch(query)
    if not res["ok"]:
        fail = {
            "status": "unreachable",
            "case_id": cfg["case_id"],
            "query": query,
            "attempts": res["attempts"],
            "command": command,
            "recorded_at": _now(),
        }
        p = (
            REPO
            / "out"
            / "reference_osm"
            / f"fetch_failed_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.json"
        )
        _write(p, ro.dumps(fail))
        print(f"all Overpass endpoints failed; record: {_rel(p)}")
        return 2
    body: bytes = res["body"]
    data = json.loads(body)
    feats, skipped = ro.outline_features(data)
    ok = [a for a in res["attempts"] if a.get("http_status") == 200][0]
    prov = {
        "name": f"{cfg['case_id']} mine outline from OpenStreetMap",
        "data_status": "public_observation",
        "case_id": cfg["case_id"],
        "source": {
            "name": "OpenStreetMap via Overpass API",
            "endpoint": ok["endpoint"],
            "query": query,
            "query_bbox_wgs84": qbox,
            "aoi_bbox_wgs84": cfg["bbox"],
            "requested_at": ok["requested_at"],
            "http_status": ok["http_status"],
            "attempts": res["attempts"],
            "osm_base_timestamp": data.get("osm3s", {}).get("timestamp_osm_base"),
            "response_sha256": ro.sha256_bytes(body),
            "response_bytes": len(body),
            "user_agent": ro.USER_AGENT,
        },
        "license": ro.OSM_LICENSE,
        "attribution": ro.OSM_ATTRIBUTION,
        "copyright_page": ro.OSM_COPYRIGHT_PAGE,
        "selection": {
            "mine_site": [f"{k}={v}" for k, v in ro.SITE_TAGS],
            "mine_related": [f"{k}={v}" for k, v in ro.RELATED_TAGS],
            "note": "mine_site polygons are tagged as a mine in OSM. mine_related polygons carry quarry, spoil-heap or industrial tags; OSM does not say they belong to the mine.",
            "not_converted": skipped,
        },
        "command": command,
        "code": _git(),
        "caveats": [
            "Volunteer-mapped outlines with no survey date or accuracy statement.",
            "Not derived from this pipeline and not used to tune it; not ground truth.",
        ],
    }
    out = Path(args.out)
    _write(out, ro.dumps(ro.feature_collection(feats, prov)))
    raw = (
        REPO
        / "out"
        / "reference_osm"
        / f"overpass_{cfg['case_id']}_{ok['requested_at'].replace(':', '')}.json"
    )
    raw.parent.mkdir(parents=True, exist_ok=True)
    raw.write_bytes(body)
    print(f"{len(feats)} polygons -> {_rel(out)} (raw response: {_rel(raw)})")
    return 0


def _grid(results: dict[str, Any]) -> cs.Grid:
    from affine import Affine
    from rasterio.crs import CRS

    g = results["aoi"]["grid"]
    return cs.Grid(
        crs=CRS.from_string(g["crs"]),
        transform=Affine(*g["transform"]),
        width=g["width"],
        height=g["height"],
        window_bounds=tuple(g["bounds"]),
    )


def _read_tif(path: Path) -> np.ndarray:
    import rasterio

    with rasterio.open(path) as src:
        return src.read(1)


def cmd_overlap(args: argparse.Namespace) -> int:
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    pub = PUBLIC_ROOT / cfg["case_id"]
    results = json.loads((pub / "results.json").read_text(encoding="utf-8"))
    ref_path = Path(args.reference)
    ref = json.loads(ref_path.read_text(encoding="utf-8"))
    grid = _grid(results)
    px = grid.pixel_size**2
    shape = (grid.height, grid.width)
    ch = results["change"]

    # Flag layers ----------------------------------------------------------
    patches = json.loads((pub / "patches.geojson").read_text(encoding="utf-8"))
    flags_pub = np.zeros(shape, dtype="uint8")
    for code, cls in ((1, "increase"), (2, "decrease")):
        sel = [f for f in patches["features"] if f["properties"]["change_class"] == cls]
        flags_pub[ro.rasterize_geoms(ro.to_grid_geoms(sel, grid.crs), grid)] = code
    bases: dict[str, dict[str, Any]] = {
        "published_patches_geojson": {
            "flags": flags_pub,
            "valid": np.ones(shape, dtype=bool),
            "file": _rel(pub / "patches.geojson"),
            "sha256": _sha(pub / "patches.geojson"),
            "what": "patches >= min_patch_ha as published (simplified polygons, re-rasterised at pixel centres); valid mask = whole grid",
            "fidelity": {
                "increase_pixels_rasterised": int((flags_pub == 1).sum()),
                "increase_pixels_in_results_json": ch["increase_pixels_in_patches"],
                "decrease_pixels_rasterised": int((flags_pub == 2).sum()),
                "decrease_pixels_in_results_json": ch["decrease_pixels_in_patches"],
            },
        }
    }
    if args.local_run_dir:
        run_dir = Path(args.local_run_dir)
        classes = _read_tif(run_dir / "change_classes.tif")
        delta = _read_tif(run_dir / f"delta_{cfg['index']}.tif").astype("float64")
        valid = np.isfinite(delta)
        t = float(results["threshold"]["value"])
        raw = np.zeros(shape, dtype="uint8")
        raw[valid & (delta > t)] = 1
        raw[valid & (delta < -t)] = 2
        bases["local_change_classes_tif"] = {
            "flags": classes,
            "valid": valid,
            "file": _rel(run_dir / "change_classes.tif"),
            "sha256": _sha(run_dir / "change_classes.tif"),
            "what": "patch pixels exactly as written by the published run; valid = finite delta; same flag layer as reference_cos.json agreement_matrix",
            "fidelity": {
                "increase_pixels": int((classes == 1).sum()),
                "increase_pixels_in_results_json": ch["increase_pixels_in_patches"],
                "decrease_pixels": int((classes == 2).sum()),
                "decrease_pixels_in_results_json": ch["decrease_pixels_in_patches"],
            },
        }
        bases["local_raw_flags_from_delta"] = {
            "flags": raw,
            "valid": valid,
            "file": _rel(run_dir / f"delta_{cfg['index']}.tif"),
            "sha256": _sha(run_dir / f"delta_{cfg['index']}.tif"),
            "what": f"raw flags before the patch filter: delta > {t} / delta < -{t} (published threshold); not filtered to patches >= min_patch_ha",
            "fidelity": {
                "increase_pixels": int((raw == 1).sum()),
                "increase_pixels_in_results_json": ch["increase_pixels_raw"],
                "decrease_pixels": int((raw == 2).sum()),
                "decrease_pixels_in_results_json": ch["decrease_pixels_raw"],
            },
        }

    # COS mining class for an outline-to-outline comparison -----------------
    cos: dict[str, np.ndarray] = {}
    for year, (coll, prefix) in rc.COLLECTIONS.items():
        p = pub / f"reference_{coll}.geojson"
        if p.exists():
            feats = json.loads(p.read_text(encoding="utf-8"))["features"]
            r, codes = rc.rasterize_classes(feats, prefix, grid)
            cos[year] = rc.code_mask(
                r, codes, lambda c: c.startswith(rc.MINING_PREFIXES)
            )

    # Outlines -------------------------------------------------------------
    mindat = (-7.971, 37.573)  # mine location in the case config description
    outlines: dict[str, Any] = {}
    for name, roles in OUTLINES.items():
        feats = ro.select(ref["features"], roles)
        geoms = ro.to_grid_geoms(feats, grid.crs)
        mask = ro.rasterize_geoms(geoms, grid)
        entry: dict[str, Any] = {
            "roles": list(roles),
            "osm_ids": [f["properties"]["osm_id"] for f in feats],
            "aoi_centring": ro.aoi_centring(cfg["bbox"], geoms, grid.crs, mindat),
            "flag_overlap": {
                b: ro.flag_overlap(v["flags"], mask, v["valid"], px)
                for b, v in bases.items()
            },
            "cos_mining_agreement": {
                f"cos_{y}_1.6.x": ro.mask_agreement(mask, m) for y, m in cos.items()
            },
        }
        outlines[name] = entry

    per_feature = []
    basis_key = (
        "local_raw_flags_from_delta"
        if "local_raw_flags_from_delta" in bases
        else "published_patches_geojson"
    )
    for f in ref["features"]:
        g = ro.to_grid_geoms([f], grid.crs)
        mk = ro.rasterize_geoms(g, grid)
        ov = ro.flag_overlap(
            bases[basis_key]["flags"], mk, bases[basis_key]["valid"], px
        )
        per_feature.append(
            {
                "osm_id": f["properties"]["osm_id"],
                "role": f["properties"]["role"],
                "tags": f["properties"]["tags"],
                "area_ha_full": g[0].area / 10_000,
                "pixels_in_aoi": ov["outline_pixels"],
                "increase_pixels_inside": ov["increase"]["flagged_pixels_inside"],
                "share_of_feature_flagged_increase": ov["increase"][
                    "share_of_outline_flagged"
                ],
                "decrease_pixels_inside": ov["decrease"]["flagged_pixels_inside"],
                "share_of_feature_flagged_decrease": ov["decrease"][
                    "share_of_outline_flagged"
                ],
            }
        )

    out = {
        "schema": "tesis.case_study.reference_osm_overlap.v1",
        "data_status": "observation_derived_result",
        "case_id": cfg["case_id"],
        "run_id": results["run_id"],
        "computed_at": _now(),
        "command": "python pipeline/run_reference_osm.py " + " ".join(sys.argv[1:]),
        "code": _git(),
        "reference": {
            "file": _rel(ref_path),
            "sha256": _sha(ref_path),
            "source": ref["source"],
            "license": ref["license"],
            "attribution": ref["attribution"],
        },
        "threshold": results["threshold"],
        "flag_bases": {
            k: {kk: vv for kk, vv in v.items() if kk not in ("flags", "valid")}
            for k, v in bases.items()
        },
        "outlines": outlines,
        "per_feature_basis": basis_key,
        "per_feature": per_feature,
        "caveats": [
            "OSM outlines are volunteer-mapped and undated; agreement is not ground-truth accuracy.",
            "A flag says where the bare-soil index changed, not why.",
            "Pixel counts are spatially autocorrelated; they are not independent samples.",
        ],
    }
    _write(
        Path(args.out),
        json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n",
    )
    print(f"wrote {args.out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("config")
    f.add_argument("--out", required=True)
    f.add_argument("--margin-deg", type=float, default=0.02)
    o = sub.add_parser("overlap")
    o.add_argument("config")
    o.add_argument("--reference", required=True)
    o.add_argument("--local-run-dir")
    o.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    return {"fetch": cmd_fetch, "overlap": cmd_overlap}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
