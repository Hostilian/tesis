import numpy as np

from pipeline.src import landsat_check as lc


def test_reflectance_and_nodata():
    r = lc.to_reflectance(np.array([0, 10000]))
    assert np.isnan(r[0])
    assert abs(r[1] - (10000 * 0.0000275 - 0.2)) < 1e-12


def test_clear_mask_bit6():
    assert lc.clear_mask(np.array([1 << 6, 0, (1 << 6) | 1])).tolist() == [
        True,
        False,
        True,
    ]


def test_pick_scene_lowest_cloud_then_closest():
    items = [
        {
            "id": "a",
            "properties": {"datetime": "2018-08-10T11:00:00Z", "eo:cloud_cover": 5},
        },
        {
            "id": "b",
            "properties": {"datetime": "2018-08-17T11:00:00Z", "eo:cloud_cover": 1},
        },
        {
            "id": "c",
            "properties": {"datetime": "2018-08-30T11:00:00Z", "eo:cloud_cover": 1},
        },
    ]
    assert lc.pick_scene(items, "2018-08-18T11:00:00Z")["id"] == "b"


def test_change_summary_counts():
    before = np.zeros((2, 2))
    after = np.array([[0.5, -0.5], [0.0, np.nan]])
    s = lc.change_summary(before, after, np.ones((2, 2), bool), 0.3)
    assert s["joint_valid_pixels"] == 3
    assert s["increase_pixels"] == 1 and s["decrease_pixels"] == 1


def test_run_check_degrades_when_offline(monkeypatch):
    def boom(*a, **k):
        raise ConnectionError("offline")

    monkeypatch.setattr("pipeline.src.provider_pc.fetch_sas_token", boom)
    out = lc.run_check(
        [0, 0, 1, 1], "2018-08-18T00:00:00Z", "2025-08-21T00:00:00Z", 0.3
    )
    assert out["status"] == "unavailable"
    assert "offline" in out["reason"]


def test_bsi_matches_case_study_formula():
    one = np.array([0.2])
    # swir+red = 0.6, nir+blue = 0.2 -> 0.4 / 0.8
    out = lc.bsi(
        red=one, nir=np.array([0.1]), swir=np.array([0.4]), blue=np.array([0.1])
    )
    assert abs(out[0] - 0.5) < 1e-12
