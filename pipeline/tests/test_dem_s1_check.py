import numpy as np

from pipeline.src import dem_check as dc
from pipeline.src import s1_check as sc


def test_slope_flat_and_ramp():
    assert np.allclose(dc.slope_degrees(np.zeros((3, 3)), 30, 30), 0)
    ramp = np.tile(np.arange(4) * 30.0, (4, 1))  # 30 m rise per 30 m -> 45 deg
    assert np.allclose(dc.slope_degrees(ramp, 30, 30), 45)


def test_db_and_pair():
    assert np.isnan(sc.to_db(np.array([0.0]))[0])
    assert sc.to_db(np.array([0.1]))[0] == -10
    b = [
        {
            "id": "b1",
            "properties": {"sat:relative_orbit": 45, "sat:orbit_state": "ascending"},
        }
    ]
    a = [
        {
            "id": "a0",
            "properties": {"sat:relative_orbit": 147, "sat:orbit_state": "descending"},
        },
        {
            "id": "a1",
            "properties": {"sat:relative_orbit": 45, "sat:orbit_state": "ascending"},
        },
    ]
    assert sc.pick_pair(b, a)[1]["id"] == "a1"


def test_s1_change_summary():
    s = sc.change_summary(np.array([-10.0, -10.0]), np.array([-6.0, -10.0]))
    assert s["share_increase"] == 0.5 and s["share_decrease"] == 0.0


def test_both_degrade_offline(monkeypatch):
    def boom(*a, **k):
        raise ConnectionError("offline")

    monkeypatch.setattr("pipeline.src.provider_pc.fetch_sas_token", boom)
    assert dc.run_check([0, 0, 1, 1])["status"] == "unavailable"
    assert sc.run_check([0, 0, 1, 1], "2018-08", "2025-08")["status"] == "unavailable"
