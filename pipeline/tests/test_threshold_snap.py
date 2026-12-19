"""Opt-in ``threshold_snap``: how the control_p99 rule turns the p99 into a threshold.

The default (``config_grid``) is unchanged: smallest config grid value >= p99.
``fine_grid`` snaps up on a regular step instead, and ``exact`` uses the p99
itself, so a coarse or uneven config grid cannot move the threshold (Neves-Corvo:
p99 0.0492 on the grid {0.03, 0.05, 0.075, ...}).

All arrays are small synthetic fixtures (data_status: synthetic_demonstration).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from pipeline.src import case_study as cs

REPO = Path(__file__).resolve().parents[2]
GRID = [0.03, 0.05, 0.075, 0.1, 0.15, 0.2]


def _control(p99_target: float, n: int = 10_000) -> np.ndarray:
    """Symmetric control delta whose |delta| p99 is close to ``p99_target``."""
    rng = np.random.default_rng(1)
    x = rng.uniform(-1.0, 1.0, n)
    x *= p99_target / np.percentile(np.abs(x), 99)
    return x.astype("float64")


def _raw(**over):
    raw = json.loads(
        (REPO / "pipeline/case_studies/neves_corvo_mine.json").read_text("utf-8")
    )
    raw.update(over)
    return raw


def test_default_is_config_grid_and_unchanged():
    c = _control(0.0492)
    t_default, rule_default = cs.resolve_threshold("control_p99", GRID, c)
    t_cfg, rule_cfg = cs.resolve_threshold("control_p99", GRID, c, snap="config_grid")
    assert t_default == t_cfg == 0.05
    assert rule_default == rule_cfg
    assert rule_default.startswith("control_p99: smallest grid value")


def test_published_configs_keep_the_default():
    for case in ("alqueva_olive", "neves_corvo_mine"):
        cfg = cs.CaseStudyConfig.from_file(REPO / f"pipeline/case_studies/{case}.json")
        assert cfg.threshold_snap == "config_grid"
        assert cfg.threshold_fine_step == 0.01
        assert "threshold_snap" not in cfg.extra


def test_exact_returns_the_p99():
    c = _control(0.2776)
    p99 = float(np.percentile(np.abs(c), 99))
    t, rule = cs.resolve_threshold("control_p99", GRID, c, snap="exact")
    assert t == p99
    assert "exact" in rule


def test_exact_ignores_the_grid_ceiling():
    # p99 above every grid value: config_grid fails loudly, exact does not.
    c = _control(0.31)
    with pytest.raises(ValueError, match="exceeds every threshold"):
        cs.resolve_threshold("control_p99", GRID, c)
    t, _ = cs.resolve_threshold("control_p99", GRID, c, snap="exact")
    assert math.isclose(t, 0.31, rel_tol=1e-9)


@pytest.mark.parametrize(
    "p99, step, expected",
    [
        (0.0492, 0.01, 0.05),
        (0.0492, 0.005, 0.05),
        (0.0406, 0.01, 0.05),
        (0.0406, 0.005, 0.045),
        (0.2776, 0.01, 0.28),
        (0.2776, 0.005, 0.28),
        (0.0304, 0.01, 0.04),
    ],
)
def test_fine_grid_snaps_up_on_the_step(p99, step, expected):
    c = _control(p99)
    t, rule = cs.resolve_threshold(
        "control_p99", GRID, c, snap="fine_grid", fine_step=step
    )
    assert t == expected
    assert t >= float(np.percentile(np.abs(c), 99))
    assert f"step {step:g}" in rule


@pytest.mark.parametrize("value", [0.05, 0.3, 0.07, 0.29, 1.0])
def test_snap_up_keeps_values_on_the_grid(value):
    # 0.05 / 0.01 = 5.000000000000001 in floats; must not jump to 0.06.
    assert cs.snap_up(value, 0.01) == value


def test_snap_up_rejects_bad_step():
    with pytest.raises(ValueError):
        cs.snap_up(0.1, 0.0)


def test_fine_grid_threshold_is_never_below_p99():
    rng = np.random.default_rng(7)
    for _ in range(200):
        c = rng.normal(0, rng.uniform(0.005, 0.2), 2_000)
        p99 = float(np.percentile(np.abs(c), 99))
        for step in (0.01, 0.005, 0.0025):
            t, _ = cs.resolve_threshold("control_p99", GRID, c, "fine_grid", step)
            assert p99 <= t < p99 + step + 1e-12


def test_unknown_snap_rejected():
    with pytest.raises(ValueError):
        cs.resolve_threshold("control_p99", GRID, _control(0.05), snap="nearest")


def test_fixed_threshold_ignores_snap():
    t, rule = cs.resolve_threshold(0.1, GRID, _control(0.05), snap="exact")
    assert (t, rule) == (0.1, "fixed in config")


def test_config_parses_and_validates_snap():
    cfg = cs.CaseStudyConfig.from_mapping(
        _raw(threshold_snap="fine_grid", threshold_fine_step=0.005)
    )
    assert cfg.threshold_snap == "fine_grid"
    assert cfg.threshold_fine_step == 0.005
    assert "threshold_snap" not in cfg.extra
    assert "threshold_fine_step" not in cfg.extra
    assert (
        cs.CaseStudyConfig.from_mapping(_raw(threshold_snap="exact")).threshold_snap
        == "exact"
    )
    with pytest.raises(ValueError, match="threshold_snap must be one of"):
        cs.CaseStudyConfig.from_mapping(_raw(threshold_snap="round"))
    with pytest.raises(ValueError, match="threshold_fine_step"):
        cs.CaseStudyConfig.from_mapping(
            _raw(threshold_snap="fine_grid", threshold_fine_step=0)
        )
    with pytest.raises(ValueError, match="only applies"):
        cs.CaseStudyConfig.from_mapping(
            _raw(threshold_snap="exact", primary_threshold=0.05)
        )
