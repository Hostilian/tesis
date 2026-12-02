"""Second land-cover reference: ESA WorldCover 10 m (2021, v200).

Optional evidence next to DGT COS. It reports which WorldCover classes cover
the AOI and which classes lie under the published Sentinel-2 change patches.
WorldCover is a global map with its own errors; it is a reference, not truth.

Graceful degradation: :func:`run_check` never raises for network or service
problems; it returns ``{"status": "unavailable", "reason": ...}``.

Data: Planetary Computer STAC, collection ``esa-worldcover`` (anonymous SAS
token, no account). Licence CC BY 4.0, (c) ESA WorldCover project 2021,
Zanaga et al. 2022, doi:10.5281/zenodo.7254221.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

import numpy as np
from numpy.typing import NDArray

WC_COLLECTION = "esa-worldcover"
WC_YEAR = "2021"
WC_CLASSES: dict[int, str] = {
    10: "tree_cover",
    20: "shrubland",
    30: "grassland",
    40: "cropland",
    50: "built_up",
    60: "bare_sparse_vegetation",
    70: "snow_ice",
    80: "permanent_water",
    90: "herbaceous_wetland",
    95: "mangroves",
    100: "moss_lichen",
}


def class_shares(
    classes: NDArray[Any], mask: NDArray[Any] | None = None
) -> dict[str, Any]:
    """Pixel count and share per WorldCover class (0 = nodata, ignored)."""
    vals = classes if mask is None else classes[mask]
    vals = vals[vals != 0]
    n = int(vals.size)
    out: dict[str, Any] = {"pixels": n, "classes": {}}
    if n == 0:
        return out
    codes, counts = np.unique(vals, return_counts=True)
    for c, k in zip(codes.tolist(), counts.tolist()):
        name = WC_CLASSES.get(int(c), f"code_{int(c)}")
        out["classes"][name] = {"pixels": int(k), "share": k / n}
    return out


def _direction(props: Mapping[str, Any]) -> str:
    for key in ("change_class", "direction", "change", "sign", "kind", "type"):
        v = str(props.get(key, "")).lower()
        if "inc" in v or v in ("+", "1", "positive"):
            return "increase"
        if "dec" in v or v in ("-", "-1", "negative"):
            return "decrease"
    return "all"


# --- network part -----------------------------------------------------------


def _read_collection(
    collection: str, asset: str, bbox: Sequence[float], datetime: str | None
) -> tuple[NDArray[Any], Any, Any, list[str]]:
    """Mosaic one asset of a Planetary Computer collection over a WGS84 box."""
    import rasterio
    from rasterio.merge import merge

    from pipeline.src.case_study import _gdal_env
    from pipeline.src.provider_pc import fetch_sas_token, open_pc_catalog, sign_href

    token = fetch_sas_token(collection)
    kw: dict[str, Any] = {"collections": [collection], "bbox": list(bbox)}
    if datetime:
        kw["datetime"] = datetime
    items = list(open_pc_catalog().search(**kw).items())
    if not items:
        raise LookupError(f"no {collection} item for this AOI")
    with _gdal_env():
        srcs = [rasterio.open(sign_href(it.assets[asset].href, token)) for it in items]
        try:
            nodata = srcs[0].nodata if srcs[0].nodata is not None else 0
            arr, transform = merge(srcs, bounds=tuple(bbox), nodata=nodata)
            crs = srcs[0].crs
        finally:
            for s in srcs:
                s.close()
    return arr[0], transform, crs, [it.id for it in items]


def _read(bbox: Sequence[float]) -> tuple[NDArray[Any], Any, Any, list[str]]:
    return _read_collection(WC_COLLECTION, "map", bbox, WC_YEAR)


def _patch_masks(
    path: str, shape: tuple[int, ...], transform: Any, crs: Any
) -> dict[str, Any]:
    import json

    from rasterio.features import rasterize
    from rasterio.warp import transform_geom

    with open(path, encoding="utf-8") as fh:
        gj = json.load(fh)
    src_crs = (gj.get("crs") or {}).get("properties", {}).get("name", "EPSG:4326")
    groups: dict[str, list[Any]] = {}
    for f in gj.get("features", []):
        geom = transform_geom(src_crs, crs, f["geometry"])
        groups.setdefault(_direction(f.get("properties") or {}), []).append(geom)
    return {
        k: rasterize(
            g, out_shape=shape, transform=transform, fill=0, default_value=1
        ).astype(bool)
        for k, g in groups.items()
    }


def run_check(bbox: Sequence[float], patches_path: str | None = None) -> dict[str, Any]:
    """Class shares in the AOI box and under the change patches; never raises on I/O."""
    from pipeline.src.provider_pc import redact_url

    try:
        classes, transform, crs, ids = _read(bbox)
        result: dict[str, Any] = {
            "status": "ok",
            "data_status": "public_observation",
            "source": f"Planetary Computer STAC {WC_COLLECTION} {WC_YEAR}",
            "licence": "CC BY 4.0, ESA WorldCover project 2021",
            "items": ids,
            "aoi_box": class_shares(classes),
        }
        if patches_path:
            masks = _patch_masks(patches_path, classes.shape, transform, crs)
            result["under_change_patches"] = {
                "data_status": "observation_derived_result",
                **{k: class_shares(classes, m) for k, m in masks.items()},
            }
    except Exception as exc:  # noqa: BLE001 - optional source, degrade gracefully
        return {
            "status": "unavailable",
            "reason": redact_url(f"{type(exc).__name__}: {exc}")[:300],
        }
    return result
