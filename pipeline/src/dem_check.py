"""Terrain context: Copernicus DEM GLO-30 elevation and slope under change patches.

Optional evidence. It tells whether change patches sit on flat or steep ground
(useful at Neves-Corvo, where tailings and pits change the terrain). It does not
measure terrain change: GLO-30 is one snapshot (radar data 2011-2015).

Graceful degradation: :func:`run_check` returns ``{"status": "unavailable",
"reason": ...}`` on any network or service problem.

Data: Planetary Computer STAC ``cop-dem-glo-30`` (anonymous SAS token).
Licence: Copernicus DEM GLO-30, (c) DLR e.V. 2010-2014 and (c) Airbus 2014-2018,
provided under COPERNICUS by the European Union and ESA; free use with attribution.
"""

from __future__ import annotations

from typing import Any, Sequence

import numpy as np
from numpy.typing import NDArray

DEM_COLLECTION = "cop-dem-glo-30"


def slope_degrees(z: NDArray[Any], dx_m: float, dy_m: float) -> NDArray[Any]:
    """Slope in degrees from a DEM with pixel sizes in metres."""
    gy, gx = np.gradient(z.astype("float64"), dy_m, dx_m)
    out: NDArray[Any] = np.degrees(np.arctan(np.hypot(gx, gy)))
    return out


def pixel_size_m(transform: Any, lat_deg: float) -> tuple[float, float]:
    """Metres per pixel for a geographic (degree) transform at a latitude."""
    dx = abs(transform.a) * 111_320.0 * np.cos(np.radians(lat_deg))
    dy = abs(transform.e) * 110_574.0
    return float(dx), float(dy)


def stats(values: NDArray[Any]) -> dict[str, Any]:
    v = values[np.isfinite(values)]
    if v.size == 0:
        return {"pixels": 0}
    return {
        "pixels": int(v.size),
        "mean": float(v.mean()),
        "median": float(np.median(v)),
        "p05": float(np.percentile(v, 5)),
        "p95": float(np.percentile(v, 95)),
    }


def run_check(bbox: Sequence[float], patches_path: str | None = None) -> dict[str, Any]:
    from pipeline.src.provider_pc import redact_url
    from pipeline.src.worldcover_check import _patch_masks, _read_collection

    try:
        z, transform, crs, ids = _read_collection(DEM_COLLECTION, "data", bbox, None)
        z = z.astype("float64")
        z[z < -1000] = np.nan
        lat = (bbox[1] + bbox[3]) / 2
        slope = slope_degrees(z, *pixel_size_m(transform, lat))
        out: dict[str, Any] = {
            "status": "ok",
            "data_status": "public_observation",
            "source": f"Planetary Computer STAC {DEM_COLLECTION}",
            "licence": "Copernicus DEM GLO-30, (c) DLR/Airbus, provided under COPERNICUS by the EU and ESA",
            "items": ids,
            "note": "Single snapshot (2011-2015 acquisitions); not a terrain-change measurement.",
            "aoi_box": {"elevation_m": stats(z), "slope_deg": stats(slope)},
        }
        if patches_path:
            masks = _patch_masks(patches_path, z.shape, transform, crs)
            out["under_change_patches"] = {
                "data_status": "observation_derived_result",
                **{
                    k: {"elevation_m": stats(z[m]), "slope_deg": stats(slope[m])}
                    for k, m in masks.items()
                },
            }
    except Exception as exc:  # noqa: BLE001 - optional source, degrade gracefully
        return {
            "status": "unavailable",
            "reason": redact_url(f"{type(exc).__name__}: {exc}")[:300],
        }
    return out
