"""Second-sensor check: Landsat 8/9 Collection 2 Level-2 NDVI change.

Optional evidence next to the Sentinel-2 case study. It answers one question:
does an independent sensor (Landsat, 30 m) see the same direction and rough
size of NDVI change inside the same AOI and the same season?

Graceful degradation: :func:`run_check` never raises for network or service
problems. It returns ``{"status": "unavailable", "reason": ...}`` instead, so
the main case study is never blocked by this optional source.

Data: Microsoft Planetary Computer STAC, collection ``landsat-c2-l2``
(public, anonymous SAS token, no account). Scale and offset for surface
reflectance follow the USGS Collection 2 Level-2 product guide:
``reflectance = DN * 0.0000275 - 0.2``. QA_PIXEL bit 6 = clear.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Mapping, Sequence

import numpy as np
from numpy.typing import NDArray

LANDSAT_COLLECTION = "landsat-c2-l2"
LANDSAT_PLATFORMS = ("landsat-8", "landsat-9")
SR_SCALE = 0.0000275
SR_OFFSET = -0.2
QA_CLEAR_BIT = 6
PIXEL_AREA_HA = 30 * 30 / 10_000


def to_reflectance(dn: NDArray[Any]) -> NDArray[Any]:
    """Collection 2 L2 surface reflectance; DN 0 is nodata."""
    out = dn.astype("float64") * SR_SCALE + SR_OFFSET
    out[dn == 0] = np.nan
    return out


def clear_mask(qa: NDArray[Any]) -> NDArray[Any]:
    """True where QA_PIXEL marks the pixel clear (bit 6)."""
    return ((qa.astype("uint32") >> QA_CLEAR_BIT) & 1).astype(bool)


def ndvi(red: NDArray[Any], nir: NDArray[Any]) -> NDArray[Any]:
    with np.errstate(divide="ignore", invalid="ignore"):
        out: NDArray[Any] = (nir - red) / (nir + red)
    return out


def date_window(iso: str, days: int) -> str:
    """STAC datetime range of +/- ``days`` around an ISO timestamp."""
    d = datetime.fromisoformat(iso.replace("Z", "+00:00")).date()
    return f"{d - timedelta(days=days)}/{d + timedelta(days=days)}"


def pick_scene(
    items: Sequence[Mapping[str, Any]], target_iso: str
) -> Mapping[str, Any]:
    """Lowest cloud cover; ties broken by closeness to the target date."""
    t = datetime.fromisoformat(target_iso.replace("Z", "+00:00"))

    def key(it: Mapping[str, Any]) -> tuple[float, float]:
        p = it["properties"]
        dt = datetime.fromisoformat(p["datetime"].replace("Z", "+00:00"))
        return (float(p.get("eo:cloud_cover", 100.0)), abs((dt - t).total_seconds()))

    if not items:
        raise LookupError("no Landsat scene in the date window")
    return min(items, key=key)


def change_summary(
    before: NDArray[Any], after: NDArray[Any], valid: NDArray[Any], threshold: float
) -> dict[str, Any]:
    """Statistics of after - before NDVI on jointly valid pixels."""
    d = (after - before)[valid & np.isfinite(before) & np.isfinite(after)]
    n = int(d.size)
    if n == 0:
        return {"joint_valid_pixels": 0}
    inc = int((d >= threshold).sum())
    dec = int((d <= -threshold).sum())
    return {
        "joint_valid_pixels": n,
        "joint_valid_fraction": n / int(valid.size),
        "delta_mean": float(d.mean()),
        "delta_median": float(np.median(d)),
        "delta_p05": float(np.percentile(d, 5)),
        "delta_p95": float(np.percentile(d, 95)),
        "threshold_from_sentinel2": threshold,
        "increase_pixels": inc,
        "decrease_pixels": dec,
        "increase_area_ha_unfiltered": inc * PIXEL_AREA_HA,
        "decrease_area_ha_unfiltered": dec * PIXEL_AREA_HA,
        "increase_share_of_valid": inc / n,
    }


# --- network part (not unit-tested; wrapped by run_check) -------------------


def _search(bbox: Sequence[float], window: str, max_cloud: float) -> list[Any]:
    from pipeline.src.provider_pc import open_pc_catalog

    search = open_pc_catalog().search(
        collections=[LANDSAT_COLLECTION],
        bbox=list(bbox),
        datetime=window,
        query={
            "platform": {"in": list(LANDSAT_PLATFORMS)},
            "eo:cloud_cover": {"lt": max_cloud},
        },
        max_items=50,
    )
    return list(search.items())


def _read_window(href: str, bbox: Sequence[float], token: str) -> NDArray[Any]:
    import rasterio
    from rasterio.warp import transform_bounds
    from rasterio.windows import from_bounds

    from pipeline.src.case_study import _gdal_env
    from pipeline.src.provider_pc import sign_href

    with _gdal_env(), rasterio.open(sign_href(href, token)) as ds:
        b = transform_bounds("EPSG:4326", ds.crs, *bbox, densify_pts=21)
        win = from_bounds(*b, transform=ds.transform).round_offsets().round_lengths()
        return np.asarray(ds.read(1, window=win, boundless=True, fill_value=0))


def bsi(red: Any, nir: Any, swir: Any, blue: Any) -> Any:
    """Bare-soil index, same formula as the Sentinel-2 case study."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return ((swir + red) - (nir + blue)) / ((swir + red) + (nir + blue))


def _load(
    item: Any, bbox: Sequence[float], token: str, index: str = "ndvi"
) -> tuple[Any, Any]:
    def band(key: str) -> Any:
        return to_reflectance(_read_window(item.assets[key].href, bbox, token))

    red, nir = band("red"), band("nir08")
    qa = _read_window(item.assets["qa_pixel"].href, bbox, token)
    if index == "bsi":
        return bsi(red, nir, band("swir16"), band("blue")), clear_mask(qa)
    return ndvi(red, nir), clear_mask(qa)


def run_check(
    bbox: Sequence[float],
    before_iso: str,
    after_iso: str,
    threshold: float,
    days: int = 16,
    max_cloud: float = 10.0,
    index: str = "ndvi",
) -> dict[str, Any]:
    """Full check. Returns a JSON-ready dict; status 'unavailable' on any I/O failure."""
    from pipeline.src.provider_pc import fetch_sas_token, redact_url

    try:
        token = fetch_sas_token(LANDSAT_COLLECTION)
        chosen = {}
        for name, iso in (("before", before_iso), ("after", after_iso)):
            items = _search(bbox, date_window(iso, days), max_cloud)
            dicts = [it.to_dict() for it in items]
            pick = pick_scene(dicts, iso)
            chosen[name] = next(it for it in items if it.id == pick["id"])
        nb, vb = _load(chosen["before"], bbox, token, index)
        na, va = _load(chosen["after"], bbox, token, index)
        if nb.shape != na.shape:
            h, w = min(nb.shape[0], na.shape[0]), min(nb.shape[1], na.shape[1])
            nb, vb, na, va = nb[:h, :w], vb[:h, :w], na[:h, :w], va[:h, :w]
    except Exception as exc:  # noqa: BLE001 - optional source, degrade gracefully
        return {
            "status": "unavailable",
            "reason": redact_url(f"{type(exc).__name__}: {exc}")[:300],
        }
    return {
        "status": "ok",
        "data_status": "observation_derived_result",
        "source": "Planetary Computer STAC " + LANDSAT_COLLECTION,
        "scenes": {
            k: {
                "id": it.id,
                "datetime": it.properties.get("datetime"),
                "platform": it.properties.get("platform"),
                "eo_cloud_cover": it.properties.get("eo:cloud_cover"),
            }
            for k, it in chosen.items()
        },
        "index": index,
        "pixel_size_m": 30,
        "note": "Unfiltered pixel counts (no minimum patch). Not the same grid as Sentinel-2.",
        "summary": change_summary(nb, na, vb & va, threshold),
    }
