"""Independent reference: Portuguese land-use/land-cover map (COS, DGT).

COS Série 2 (COS2018v4, COS2025v1) is produced by the Direção-Geral do
Território by visual interpretation of very high resolution orthophotos (minimum mapping unit
0.5 ha for both COS2018v4 and COS2025v1, which share one specification; DGT, July 2026) and is
published as open data under CC-BY via an OGC API - Features service.

It is used here as an *independent* reference for the Sentinel-2 change
flags: it was not derived from this pipeline and it was not used to tune it.
Agreement with COS is not ground truth accuracy: COS has its own
interpretation errors, generalisation (MMU) and reference-date mismatch.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping, Sequence

import numpy as np
from numpy.typing import NDArray

OGC_API = "https://ogcapi.dgterritorio.gov.pt"
COS_LICENSE = "CC-BY (dados.gov.pt: 'Carta de Uso e Ocupação do Solo (COS) - Série 2 - (2018v4 - 2025v1)')"
COS_ATTRIBUTION = "Carta de Uso e Ocupação do Solo (COS) 2018v4 / 2025v1, Direção-Geral do Território (DGT)"
COS_DATASET_PAGE = "https://dados.gov.pt/datasets/carta-de-uso-e-ocupacao-do-solo-cos-serie-2-2018v4-2025v1"

COLLECTIONS = {
    "2018": ("cos2018v4", "cos18v4"),
    "2025": ("cos2025v1", "cos25v1"),
}

PERMANENT_CROP_PREFIX = "2.2."  # 2.2.1 vineyards, 2.2.2 orchards, 2.2.3 olive groves
MINING_PREFIXES = (
    "1.6.",
)  # 1.6.x mines and quarries (e.g. 1.6.1.1 "Minas a céu aberto") in COS Série 2


# The DGT server refuses any page that starts at offset >= 1000 (HTTP 429;
# checked 19 Dec 2026: offset=1000&limit=10 -> 429, offset=0 -> 200), so plain
# offset paging cannot return more than 1,000 features for one query.
DGT_MAX_OFFSET = 1000
# Integer primary key of the DGT COS collections, used for keyset paging.
DGT_KEY_PROPERTY = "ogc_fid"


class TruncatedFetchError(RuntimeError):
    """Raised when a COS fetch cannot show that it returned every matching feature."""


def _bbox_param(bbox: Sequence[float]) -> str:
    return ",".join(f"{v:.6f}" for v in bbox)


def _get_pages(
    url: str,
    params: dict[str, Any],
    timeout: int,
    max_offset: int,
    stop_before_cap: bool,
) -> tuple[int | None, list[dict[str, Any]], bool]:
    """Follow ``next`` links from one query.

    Returns ``(numberMatched of the first page, features, more_left)``.
    ``more_left`` is true when the server still offers a page but the next
    offset would reach ``max_offset``; with ``stop_before_cap`` false that
    raises instead.
    """
    import requests

    feats: list[dict[str, Any]] = []
    matched: int | None = None
    first = True
    next_url: str | None = url
    next_params: dict[str, Any] | None = params
    while next_url:
        if not first and len(feats) >= max_offset:
            if stop_before_cap:
                return matched, feats, True
            raise TruncatedFetchError(
                f"{len(feats)} features read and the server offers another page, but it "
                f"refuses offsets >= {max_offset}; the result would be truncated ({url}, {params})"
            )
        r = requests.get(next_url, params=next_params, timeout=timeout)
        r.raise_for_status()
        d = r.json()
        if first:
            nm = d.get("numberMatched")
            matched = int(nm) if nm is not None else None
            first = False
        feats.extend(d.get("features", []))
        nxt = [link["href"] for link in d.get("links", []) if link.get("rel") == "next"]
        next_url, next_params = (nxt[0], None) if nxt else (None, None)
    return matched, feats, False


def fetch_features(
    collection: str,
    bbox: Sequence[float],
    page_size: int = 500,
    timeout: int = 120,
    max_offset: int = DGT_MAX_OFFSET,
    key_property: str = DGT_KEY_PROPERTY,
) -> list[dict[str, Any]]:
    """All features of an OGC API - Features collection that intersect a WGS84 bbox.

    A query whose ``numberMatched`` is at most ``max_offset`` is paged exactly
    as before (same requests, same feature order). Larger queries cannot be
    offset-paged on the DGT server, so they are read in keyset chunks: the same
    bbox, sorted by ``key_property``, with a CQL2 filter
    ``key_property > <last key read>`` for each new chunk. This keeps the
    server's own bbox test (which is not exact near box edges, so splitting
    the box into tiles would change the result) and only changes the paging.

    The total is checked against the server's ``numberMatched``; whenever the
    result could be incomplete, :class:`TruncatedFetchError` is raised.
    """
    url = f"{OGC_API}/collections/{collection}/items"
    base: dict[str, Any] = {"f": "json", "limit": page_size, "bbox": _bbox_param(bbox)}
    matched, feats, more_left = _get_pages(
        url, dict(base), timeout, max_offset, stop_before_cap=True
    )
    if matched is None:
        # No count to check against: accept plain paging only if it ended
        # before the cap.
        if more_left:
            raise TruncatedFetchError(
                f"{collection} bbox {base['bbox']}: no numberMatched and {len(feats)} features "
                f"read before the offset cap ({max_offset}); the result would be truncated"
            )
        return feats
    if matched <= max_offset:
        if len(feats) != matched:
            raise TruncatedFetchError(
                f"{collection} bbox {base['bbox']}: server matched {matched} features "
                f"but {len(feats)} were returned"
            )
        return feats

    # Keyset paging for queries over the offset cap.
    out: list[dict[str, Any]] = []
    last: int | None = None
    while True:
        params = dict(base, sortby=key_property)
        if last is not None:
            params["filter"] = f"{key_property} > {last}"
            params["filter-lang"] = "cql2-text"
        chunk_matched, chunk, _ = _get_pages(
            url, params, timeout, max_offset, stop_before_cap=True
        )
        expected = matched - len(out)
        if chunk_matched != expected:
            raise TruncatedFetchError(
                f"{collection} bbox {base['bbox']}: keyset chunk after {key_property} {last} "
                f"matched {chunk_matched}, expected {expected} (filter or sort not applied, "
                "or the collection changed while reading)"
            )
        keys = [int(f["properties"][key_property]) for f in chunk]
        if (
            not keys
            or any(b <= a for a, b in zip(keys, keys[1:]))
            or (last is not None and keys[0] <= last)
        ):
            raise TruncatedFetchError(
                f"{collection} bbox {base['bbox']}: keyset chunk after {key_property} {last} "
                "is empty or not strictly increasing; cannot page safely"
            )
        out.extend(chunk)
        last = keys[-1]
        if len(out) >= matched:
            break
    if (
        len(out) != matched
        or len({int(f["properties"][key_property]) for f in out}) != matched
    ):
        raise TruncatedFetchError(
            f"{collection} bbox {base['bbox']}: server matched {matched} features "
            f"but {len(out)} were returned by keyset paging"
        )
    return out


def grid_footprint_wgs84(grid: Any, step_m: float = 100.0) -> Any:
    """Outline of the analysis grid (pixel edges) as a WGS84 polygon.

    The grid is a projected (UTM) rectangle, so in longitude/latitude it is not
    the AOI box: about 2.5 % of the Alqueva grid lies outside the box. Edges are
    densified every ``step_m`` metres before reprojection so the outline stays
    within a few millimetres of the true grid edge.
    """
    from pyproj import Transformer
    from shapely.geometry import box
    from shapely.ops import transform as shp_transform

    t = grid.transform
    x0, y0 = t.c, t.f
    x1, y1 = x0 + grid.width * t.a, y0 + grid.height * t.e
    outline = box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)).segmentize(step_m)
    to_wgs84 = Transformer.from_crs(grid.crs, "EPSG:4326", always_xy=True).transform
    return shp_transform(to_wgs84, outline)


def class_codes(features: Iterable[Mapping[str, Any]], prefix: str) -> list[str]:
    return sorted({str(f["properties"][f"{prefix}_n4_c"]) for f in features})


def rasterize_classes(
    features: Sequence[Mapping[str, Any]], prefix: str, grid: Any
) -> tuple[NDArray[Any], list[str]]:
    """Burn level-4 class codes onto the case-study grid; returns (index raster, code list)."""
    from pyproj import Transformer
    from rasterio import features as rfeatures
    from shapely.geometry import mapping, shape
    from shapely.ops import transform as shp_transform

    codes = class_codes(features, prefix)
    lookup = {c: i + 1 for i, c in enumerate(codes)}  # 0 = no reference polygon
    to_grid = Transformer.from_crs("EPSG:4326", grid.crs, always_xy=True).transform
    shapes = []
    for f in features:
        geom = shp_transform(to_grid, shape(f["geometry"]))
        shapes.append((mapping(geom), lookup[str(f["properties"][f"{prefix}_n4_c"])]))
    raster = rfeatures.rasterize(
        shapes,
        out_shape=(grid.height, grid.width),
        transform=grid.transform,
        fill=0,
        dtype="uint16",
        all_touched=False,
    )
    return raster, codes


def code_mask(
    raster: NDArray[Any], codes: Sequence[str], predicate: Any
) -> NDArray[Any]:
    hits = [i + 1 for i, c in enumerate(codes) if predicate(c)]
    return np.isin(raster, hits)


def agreement_matrix(
    flags: NDArray[Any],
    reference: Mapping[str, NDArray[Any]],
    valid: NDArray[Any],
    pixel_area_m2: float,
) -> list[dict[str, Any]]:
    """Share of each reference category flagged as increase (1) / decrease (2) / none (0)."""
    rows = []
    n_valid = int(valid.sum())
    inc_total = int(((flags == 1) & valid).sum())
    dec_total = int(((flags == 2) & valid).sum())
    for name, ref in reference.items():
        m = ref & valid
        n = int(m.sum())
        rows.append(
            {
                "reference_category": name,
                "pixels": n,
                "area_ha": n * pixel_area_m2 / 10_000,
                "share_of_aoi": n / n_valid if n_valid else None,
                "share_of_all_increase_flags_in_category": (
                    int(((flags == 1) & m).sum()) / inc_total if inc_total else None
                ),
                "share_of_all_decrease_flags_in_category": (
                    int(((flags == 2) & m).sum()) / dec_total if dec_total else None
                ),
                "share_flagged_increase": float((flags[m] == 1).mean()) if n else None,
                "share_flagged_decrease": float((flags[m] == 2).mean()) if n else None,
                "share_not_flagged": float((flags[m] == 0).mean()) if n else None,
            }
        )
    return rows


def binary_agreement(pred: NDArray[Any], ref: NDArray[Any]) -> dict[str, Any]:
    tp = int((pred & ref).sum())
    fp = int((pred & ~ref).sum())
    fn = int((~pred & ref).sum())
    tn = int((~pred & ~ref).sum())
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    f1 = 2 * precision * recall / (precision + recall) if precision and recall else None
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


def polygon_units(
    features_2025: Sequence[Mapping[str, Any]], prefix: str, grid: Any
) -> NDArray[Any]:
    """Raster of 2025 COS polygon ids (1..n) used as the evaluation unit."""
    from pyproj import Transformer
    from rasterio import features as rfeatures
    from shapely.geometry import mapping, shape
    from shapely.ops import transform as shp_transform

    to_grid = Transformer.from_crs("EPSG:4326", grid.crs, always_xy=True).transform
    shapes = [
        (mapping(shp_transform(to_grid, shape(f["geometry"]))), i + 1)
        for i, f in enumerate(features_2025)
    ]
    units = rfeatures.rasterize(
        shapes,
        out_shape=(grid.height, grid.width),
        transform=grid.transform,
        fill=0,
        dtype="int32",
    )
    return np.asarray(units)


def polygon_agreement(
    units: NDArray[Any],
    pred_pixels: NDArray[Any],
    ref_pixels: NDArray[Any],
    valid: NDArray[Any],
    min_pixels: int,
    share: float = 0.5,
) -> dict[str, Any]:
    """Unit = 2025 COS polygon clipped to the AOI (>= min_pixels valid pixels).

    A unit is reference-positive if >= ``share`` of its pixels are in the
    reference category, and detected if >= ``share`` of its pixels are flagged.
    Polygon units reduce the pixel-level spatial autocorrelation problem but do
    not remove it (neighbouring polygons are not independent).
    """
    ids = units[valid & (units > 0)]
    n_ids = int(units.max()) + 1
    count = np.bincount(ids, minlength=n_ids)
    pred_c = np.bincount(units[valid & (units > 0) & pred_pixels], minlength=n_ids)
    ref_c = np.bincount(units[valid & (units > 0) & ref_pixels], minlength=n_ids)
    keep = count >= min_pixels
    keep[0] = False
    pred = (pred_c[keep] / count[keep]) >= share
    ref = (ref_c[keep] / count[keep]) >= share
    out = binary_agreement(pred, ref)
    out.update(
        {
            "units_evaluated": int(keep.sum()),
            "min_unit_pixels": min_pixels,
            "majority_share": share,
        }
    )
    return out
