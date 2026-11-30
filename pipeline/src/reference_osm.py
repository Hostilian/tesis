"""Second independent reference: mine outlines from OpenStreetMap (Overpass API).

OpenStreetMap (OSM) outlines are drawn by volunteers, mostly from aerial
imagery. They are not dated and carry no accuracy statement. Here they serve
only as a *second* outline of the Neves-Corvo mine, independent of both this
pipeline and the DGT COS map: an overlap with the change flags says where
flags fall relative to a mapped mine area, not why the surface changed.

Licence: ODbL 1.0, attribution "(c) OpenStreetMap contributors". A combined
database built from OSM data must also be shared under ODbL.
"""

from __future__ import annotations

import hashlib
import json
import time
from typing import Any, Iterable, Mapping, Sequence

import numpy as np
from numpy.typing import NDArray

OVERPASS_ENDPOINTS = (
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
)
OSM_LICENSE = "ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/)"
OSM_ATTRIBUTION = "(c) OpenStreetMap contributors"
OSM_COPYRIGHT_PAGE = "https://www.openstreetmap.org/copyright"
USER_AGENT = "thesis-research-script/1.0 (academic, non-commercial)"

# Tags that mark a polygon as part of a mine, in order of how direct the evidence is.
SITE_TAGS = (("industrial", "mine"),)  # explicitly tagged as a mine
RELATED_TAGS = (
    ("landuse", "quarry"),
    ("man_made", "spoil_heap"),
    ("landuse", "industrial"),
)  # mine-like or industrial land; OSM does not say these belong to the mine


def build_query(bbox: Sequence[float], timeout: int = 90) -> str:
    """Overpass QL for mine-related polygons in a WGS84 (W, S, E, N) bbox."""
    w, s, e, n = bbox
    b = f"({s:.4f},{w:.4f},{n:.4f},{e:.4f})"
    parts = []
    for k, v in SITE_TAGS + RELATED_TAGS:
        parts.append(f'way["{k}"="{v}"]{b};')
        parts.append(f'relation["{k}"="{v}"]{b};')
    parts.append(f'node["man_made"="mineshaft"]{b};')
    return f"[out:json][timeout:{timeout}];(" + "".join(parts) + ");out body geom;"


def fetch(
    query: str, endpoints: Sequence[str] = OVERPASS_ENDPOINTS, timeout: int = 150
) -> dict[str, Any]:
    """POST the query to each endpoint until one answers with HTTP 200.

    Returns a record with the response body and one attempt entry per endpoint
    (UTC time, HTTP status or error text), so a failure is documented too.
    """
    import requests

    attempts: list[dict[str, Any]] = []
    for url in endpoints:
        t0 = time.time()
        rec: dict[str, Any] = {
            "endpoint": url,
            "requested_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0)),
        }
        try:
            r = requests.post(
                url,
                data={"data": query},
                headers={"User-Agent": USER_AGENT},
                timeout=timeout,
            )
            rec.update(http_status=r.status_code, seconds=round(time.time() - t0, 1))
            attempts.append(rec)
            if r.status_code == 200:
                return {"ok": True, "attempts": attempts, "body": r.content}
        except Exception as exc:  # network errors are recorded, not raised
            rec.update(
                error=f"{type(exc).__name__}: {exc}"[:300],
                seconds=round(time.time() - t0, 1),
            )
            attempts.append(rec)
    return {"ok": False, "attempts": attempts, "body": None}


def _role(tags: Mapping[str, str]) -> str | None:
    if any(tags.get(k) == v for k, v in SITE_TAGS):
        return "mine_site"
    if any(tags.get(k) == v for k, v in RELATED_TAGS):
        return "mine_related"
    return None


def outline_features(
    overpass: Mapping[str, Any]
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Closed OSM ways with a mine tag -> GeoJSON polygon features.

    Relations and unclosed ways are counted but not converted (none were
    returned for Neves-Corvo on 29 Nov 2026).
    """
    feats: list[dict[str, Any]] = []
    skipped = {"relations": 0, "nodes": 0, "unclosed_ways": 0, "other_tags": 0}
    for el in overpass.get("elements", []):
        tags = el.get("tags", {})
        if el["type"] == "relation":
            skipped["relations"] += 1
            continue
        if el["type"] == "node":
            skipped["nodes"] += 1
            continue
        role = _role(tags)
        if role is None:
            skipped["other_tags"] += 1
            continue
        geom = el.get("geometry") or []
        nodes = el.get("nodes") or []
        closed = len(geom) >= 4 and (
            (nodes and nodes[0] == nodes[-1])
            or (geom[0]["lat"], geom[0]["lon"]) == (geom[-1]["lat"], geom[-1]["lon"])
        )
        if not closed:
            skipped["unclosed_ways"] += 1
            continue
        ring = [[round(p["lon"], 7), round(p["lat"], 7)] for p in geom]
        feats.append(
            {
                "type": "Feature",
                "geometry": {"type": "Polygon", "coordinates": [ring]},
                "properties": {
                    "osm_type": "way",
                    "osm_id": int(el["id"]),
                    "osm_url": f"https://www.openstreetmap.org/way/{el['id']}",
                    "role": role,
                    "tags": dict(sorted(tags.items())),
                },
            }
        )
    feats.sort(
        key=lambda f: (
            f["properties"]["role"] != "mine_site",
            f["properties"]["osm_id"],
        )
    )
    return feats, skipped


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def select(
    features: Iterable[Mapping[str, Any]], roles: Sequence[str]
) -> list[Mapping[str, Any]]:
    return [f for f in features if f["properties"]["role"] in roles]


def to_grid_geoms(features: Iterable[Mapping[str, Any]], crs: Any) -> list[Any]:
    from pyproj import Transformer
    from shapely.geometry import shape
    from shapely.ops import transform as shp_transform

    tr = Transformer.from_crs("EPSG:4326", crs, always_xy=True).transform
    return [shp_transform(tr, shape(f["geometry"])) for f in features]


def rasterize_geoms(geoms: Sequence[Any], grid: Any) -> NDArray[np.bool_]:
    """Pixel-centre rasterisation (all_touched=False), same rule as the COS reference."""
    from rasterio import features as rfeatures
    from shapely.geometry import mapping

    if not geoms:
        return np.zeros((grid.height, grid.width), dtype=bool)
    r = rfeatures.rasterize(
        [(mapping(g), 1) for g in geoms],
        out_shape=(grid.height, grid.width),
        transform=grid.transform,
        fill=0,
        dtype="uint8",
        all_touched=False,
    )
    mask: NDArray[np.bool_] = np.asarray(r, dtype=bool)
    return mask


def flag_overlap(
    flags: NDArray[Any],
    outline: NDArray[np.bool_],
    valid: NDArray[np.bool_],
    pixel_area_m2: float,
) -> dict[str, Any]:
    """How the change flags (1 increase, 2 decrease) fall inside / outside an outline.

    ``enrichment`` = (share of all flags inside the outline) / (share of valid
    pixels inside the outline); 1 means flags are no more frequent inside than
    in the AOI as a whole.
    """
    o = outline & valid
    n_valid = int(valid.sum())
    n_out = int(o.sum())
    share_aoi = n_out / n_valid if n_valid else None
    out: dict[str, Any] = {
        "outline_pixels": n_out,
        "outline_area_ha": n_out * pixel_area_m2 / 10_000,
        "outline_share_of_valid_aoi": share_aoi,
        "valid_pixels": n_valid,
    }
    for code, name in ((1, "increase"), (2, "decrease")):
        f = (flags == code) & valid
        total = int(f.sum())
        inside = int((f & o).sum())
        share_in = inside / total if total else None
        out[name] = {
            "flagged_pixels": total,
            "flagged_pixels_inside": inside,
            "flagged_area_inside_ha": inside * pixel_area_m2 / 10_000,
            "share_of_flags_inside_outline": share_in,
            "share_of_outline_flagged": inside / n_out if n_out else None,
            "share_of_rest_of_aoi_flagged": (
                (total - inside) / (n_valid - n_out) if n_valid > n_out else None
            ),
            "enrichment": (
                (share_in / share_aoi) if share_in is not None and share_aoi else None
            ),
        }
    return out


def mask_agreement(a: NDArray[np.bool_], b: NDArray[np.bool_]) -> dict[str, Any]:
    """Pixel agreement of two outlines (e.g. OSM vs COS mining class)."""
    inter = int((a & b).sum())
    union = int((a | b).sum())
    na, nb = int(a.sum()), int(b.sum())
    return {
        "pixels_a": na,
        "pixels_b": nb,
        "pixels_both": inter,
        "jaccard": inter / union if union else None,
        "share_of_a_inside_b": inter / na if na else None,
        "share_of_b_inside_a": inter / nb if nb else None,
    }


def aoi_centring(
    aoi_bbox_wgs84: Sequence[float],
    outline_geoms: Sequence[Any],
    crs: Any,
    point_wgs84: Sequence[float] | None = None,
) -> dict[str, Any]:
    """Where an outline sits in the AOI, in metres of the grid CRS (B13 check).

    Offsets are outline centroid minus AOI centre (east, north). Margins are the
    distances from the outline's extent to each AOI edge; a negative margin
    means the outline crosses that edge.
    """
    from pyproj import Transformer
    from shapely.geometry import Point, box
    from shapely.ops import transform as shp_transform
    from shapely.ops import unary_union

    tr = Transformer.from_crs("EPSG:4326", crs, always_xy=True).transform
    aoi = shp_transform(tr, box(*aoi_bbox_wgs84))
    u = unary_union(list(outline_geoms))
    c_aoi, c_out = aoi.centroid, u.centroid
    ax0, ay0, ax1, ay1 = aoi.bounds
    ox0, oy0, ox1, oy1 = u.bounds
    dx, dy = c_out.x - c_aoi.x, c_out.y - c_aoi.y
    res: dict[str, Any] = {
        "aoi_width_m": ax1 - ax0,
        "aoi_height_m": ay1 - ay0,
        "outline_area_ha": u.area / 10_000,
        "outline_share_inside_aoi": (
            u.intersection(aoi).area / u.area if u.area else None
        ),
        "centroid_offset_east_m": dx,
        "centroid_offset_north_m": dy,
        "centroid_offset_m": float(np.hypot(dx, dy)),
        "centroid_offset_share_of_half_width": dx / ((ax1 - ax0) / 2),
        "centroid_offset_share_of_half_height": dy / ((ay1 - ay0) / 2),
        "margin_west_m": ox0 - ax0,
        "margin_east_m": ax1 - ox1,
        "margin_south_m": oy0 - ay0,
        "margin_north_m": ay1 - oy1,
    }
    if point_wgs84 is not None:
        p = shp_transform(tr, Point(*point_wgs84))
        res["reference_point_inside_outline"] = bool(u.contains(p))
        res["reference_point_distance_to_outline_m"] = float(u.distance(p))
    return res


def feature_collection(
    features: list[dict[str, Any]], provenance: Mapping[str, Any]
) -> dict[str, Any]:
    return {"type": "FeatureCollection", **provenance, "features": features}


def dumps(obj: Any) -> str:
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"
