"""The control_p99 rule reads the control pair over the same pixels as the change flags.

With ``exclude_water_from_change`` the change flags drop SCL water pixels. Before
this fix the control p99 still counted water, so a reservoir whose NDVI swings
between the two control dates could push the threshold up, or above the whole
grid (the 2018 mirror control pair for Alqueva: p99 0.415 > 0.40).

All arrays are small synthetic fixtures (data_status: synthetic_demonstration).
"""

from __future__ import annotations

import numpy as np
import pytest

from pipeline.src import case_study as cs
from pipeline.src import robustness as rb

GRID = [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4]


def _scene(n_land: int = 9_000, n_water: int = 1_000, seed: int = 0):
    """Land noise ~N(0, 0.05); water swings by +-0.6 (algae, turbidity, level)."""
    rng = np.random.default_rng(seed)
    land = rng.normal(0.0, 0.05, n_land)
    water = rng.choice([-0.6, 0.6], n_water) + rng.normal(0.0, 0.02, n_water)
    control = np.concatenate([land, water]).astype("float32")
    scl_before = np.full(control.shape, 4, dtype="uint8")
    scl_after = np.full(control.shape, 4, dtype="uint8")
    scl_before[n_land : n_land + n_water // 2] = 6  # water on the first date only
    scl_after[n_land + n_water // 2 :] = 6  # water on the second date only
    return control, scl_before, scl_after


def test_water_either_is_union_of_scl_class_6():
    a = np.array([6, 4, 5, 6], dtype="uint8")
    b = np.array([4, 6, 5, 6], dtype="uint8")
    assert cs.water_either(a, b).tolist() == [True, True, False, True]
    assert cs.water_either(a).tolist() == [True, False, False, True]
    with pytest.raises(ValueError):
        cs.water_either()


def test_mask_control_water_drops_water_on_either_control_date():
    control = np.array([0.1, -0.5, 0.7, np.nan, 0.02], dtype="float32")
    sb = np.array([4, 6, 4, 6, 5], dtype="uint8")
    sa = np.array([4, 4, 6, 4, 5], dtype="uint8")
    masked, n = cs.mask_control_water(control, sb, sa, exclude_water=True)
    assert n == 2  # the NaN pixel was not joint-valid, so it is not counted
    assert np.isnan(masked[[1, 2, 3]]).all()
    assert masked[0] == pytest.approx(0.1) and masked[4] == pytest.approx(0.02)
    # input is not modified
    assert np.isfinite(control[[1, 2]]).all()


def test_mask_control_water_is_identity_when_water_is_kept():
    control, sb, sa = _scene()
    masked, n = cs.mask_control_water(control, sb, sa, exclude_water=False)
    assert n == 0
    np.testing.assert_array_equal(masked, control)
    assert masked is not control


def test_mask_control_water_rejects_shape_mismatch():
    with pytest.raises(ValueError, match="shape"):
        cs.mask_control_water(
            np.zeros((2, 2)), np.zeros(4, "uint8"), np.zeros(4, "uint8"), True
        )


def test_water_no_longer_drives_the_control_threshold():
    """Regression: 10 % swinging water raised the grid; masked, the land noise sets it."""
    control, sb, sa = _scene()
    with pytest.raises(ValueError, match="exceeds every threshold"):
        cs.resolve_threshold("control_p99", GRID, control)
    masked, n = cs.mask_control_water(control, sb, sa, exclude_water=True)
    assert n == 1_000
    t, _ = cs.resolve_threshold("control_p99", GRID, masked)
    land_p99 = float(np.percentile(np.abs(control[:9_000]), 99))
    assert t == min(g for g in GRID if g >= land_p99)
    assert t <= 0.15


def test_threshold_table_control_columns_use_the_masked_control():
    control, sb, sa = _scene()
    masked, _ = cs.mask_control_water(control, sb, sa, exclude_water=True)
    (row,) = cs.threshold_table(control, masked, [0.3])
    assert row["control_valid_pixels"] == 9_000
    assert row["control_flagged_pixels"] == int((np.abs(control[:9_000]) > 0.3).sum())


def _obs(index, scl, iid):
    return cs.Observation(
        {"id": iid, "datetime": "2025-08-01T00:00:00Z"},
        {},
        scl,
        np.isin(scl, [4, 5, 6]),
        index,
    )


def _cache(exclude_water: bool):
    raw = {
        "case_id": "synthetic",
        "title": "synthetic",
        "bbox": [0, 0, 1, 1],
        "index": "ndvi",
        "before_item": "B",
        "after_item": "A",
        "control_before_item": "CB",
        "control_after_item": "A",
        "primary_threshold": "control_p99",
        "thresholds": GRID,
        "exclude_water_from_change": exclude_water,
    }
    cfg = cs.CaseStudyConfig.from_mapping(raw)
    cache = rb.ObservationCache(cfg)
    control, sb, sa = _scene()
    base = np.full(control.shape, 0.3, dtype="float32")
    cache.obs = {
        "B": _obs(base, np.full(control.shape, 4, "uint8"), "B"),
        "CB": _obs(base, sb, "CB"),
        "A": _obs(base + control, sa, "A"),
    }
    return cache


def test_robustness_compute_pair_uses_the_same_rule():
    pair = rb.compute_pair(_cache(True), "B", "A", "CB", "A", GRID)
    assert pair.threshold <= 0.15
    assert int(np.isfinite(pair.control).sum()) == 9_000
    with pytest.raises(ValueError, match="exceeds every threshold"):
        rb.compute_pair(_cache(False), "B", "A", "CB", "A", GRID)
