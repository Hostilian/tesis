"""Radar context: Sentinel-1 RTC VV backscatter change, same season, same orbit.

Optional evidence. Radar sees through cloud and responds to structure and
moisture, not greenness, so it is an independent look at the same AOI. It does
not validate NDVI flags: a different signal can change for different reasons.

Graceful degradation: :func:`run_check` returns ``{"status": "unavailable",
"reason": ...}`` on any network or service problem.

Data: Planetary Computer STAC ``sentinel-1-rtc`` (radiometrically terrain
corrected gamma0, linear power, 10 m UTM). Contains modified Copernicus
Sentinel data; RTC processing by Catalyst/PCI, terms on the PC dataset page.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

import numpy as np
from numpy.typing import NDArray

S1_COLLECTION = "sentinel-1-rtc"
DB_THRESHOLD = 3.0


def to_db(power: NDArray[Any]) -> NDArray[Any]:
    out = np.full(power.shape, np.nan)
    ok = np.isfinite(power) & (power > 0)
    out[ok] = 10 * np.log10(power[ok])
    return out


def pick_pair(
    before: Sequence[Mapping[str, Any]], after: Sequence[Mapping[str, Any]]
) -> tuple[Mapping[str, Any], Mapping[str, Any]]:
    """First before/after pair sharing relative orbit and pass direction."""

    def key(it: Mapping[str, Any]) -> tuple[Any, Any]:
        p = it["properties"]
        return (p.get("sat:relative_orbit"), p.get("sat:orbit_state"))

    for b in before:
        for a in after:
            if key(a) == key(b):
                return b, a
    raise LookupError("no before/after pair on the same orbit")


def change_summary(db_before: NDArray[Any], db_after: NDArray[Any]) -> dict[str, Any]:
    d = db_after - db_before
    d = d[np.isfinite(d)]
    if d.size == 0:
        return {"joint_valid_pixels": 0}
    return {
        "joint_valid_pixels": int(d.size),
        "delta_db_mean": float(d.mean()),
        "delta_db_median": float(np.median(d)),
        "delta_db_p05": float(np.percentile(d, 5)),
        "delta_db_p95": float(np.percentile(d, 95)),
        "threshold_db": DB_THRESHOLD,
        "share_increase": float((d >= DB_THRESHOLD).mean()),
        "share_decrease": float((d <= -DB_THRESHOLD).mean()),
    }


def _search(bbox: Sequence[float], window: str) -> list[Any]:
    from pipeline.src.provider_pc import open_pc_catalog

    return list(
        open_pc_catalog()
        .search(collections=[S1_COLLECTION], bbox=list(bbox), datetime=window)
        .items()
    )


def _read_vv(item: Any, bbox: Sequence[float], token: str, like: Any = None) -> Any:
    import rasterio
    from rasterio.enums import Resampling
    from rasterio.vrt import WarpedVRT
    from rasterio.warp import transform_bounds
    from rasterio.windows import from_bounds

    from pipeline.src.provider_pc import sign_href

    env = rasterio.Env(
        GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
        CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif,.tiff",
        GDAL_HTTP_MAX_RETRY="4",
        GDAL_HTTP_RETRY_DELAY="2",
    )
    with env, rasterio.open(sign_href(item.assets["vv"].href, token)) as ds:
        if like is None:
            b = transform_bounds("EPSG:4326", ds.crs, *bbox, densify_pts=21)
            win = (
                from_bounds(*b, transform=ds.transform).round_offsets().round_lengths()
            )
            arr = ds.read(1, window=win, boundless=True, fill_value=0)
            return arr.astype("float64"), (ds.crs, ds.window_transform(win), arr.shape)
        crs, transform, shape = like
        with WarpedVRT(
            ds,
            crs=crs,
            transform=transform,
            width=shape[1],
            height=shape[0],
            resampling=Resampling.nearest,
        ) as vrt:
            return vrt.read(1).astype("float64"), like


def run_check(
    bbox: Sequence[float], before_window: str, after_window: str
) -> dict[str, Any]:
    from pipeline.src.provider_pc import fetch_sas_token, redact_url

    try:
        token = fetch_sas_token(S1_COLLECTION)
        bi, ai = _search(bbox, before_window), _search(bbox, after_window)
        b, a = pick_pair([x.to_dict() for x in bi], [x.to_dict() for x in ai])
        b_item = next(x for x in bi if x.id == b["id"])
        a_item = next(x for x in ai if x.id == a["id"])
        vb, grid = _read_vv(b_item, bbox, token)
        va, _ = _read_vv(a_item, bbox, token, like=grid)
    except Exception as exc:  # noqa: BLE001 - optional source, degrade gracefully
        return {
            "status": "unavailable",
            "reason": redact_url(f"{type(exc).__name__}: {exc}")[:300],
        }
    return {
        "status": "ok",
        "data_status": "observation_derived_result",
        "source": f"Planetary Computer STAC {S1_COLLECTION}",
        "scenes": {
            k: {
                "id": it.id,
                "datetime": it.properties.get("datetime"),
                "relative_orbit": it.properties.get("sat:relative_orbit"),
                "orbit_state": it.properties.get("sat:orbit_state"),
            }
            for k, it in (("before", b_item), ("after", a_item))
        },
        "note": "VV gamma0 in dB; single dates, speckle not filtered. Context only.",
        "summary": change_summary(to_db(vb), to_db(va)),
    }
