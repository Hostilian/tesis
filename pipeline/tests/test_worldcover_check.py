import numpy as np

from pipeline.src import worldcover_check as wc


def test_class_shares_ignores_nodata():
    s = wc.class_shares(np.array([[40, 40], [10, 0]]))
    assert s["pixels"] == 3
    assert s["classes"]["cropland"]["pixels"] == 2
    assert abs(s["classes"]["tree_cover"]["share"] - 1 / 3) < 1e-12


def test_class_shares_with_mask():
    s = wc.class_shares(np.array([40, 10, 50]), np.array([True, False, True]))
    assert set(s["classes"]) == {"cropland", "built_up"}


def test_direction_detection():
    assert wc._direction({"direction": "increase"}) == "increase"
    assert wc._direction({"sign": "-"}) == "decrease"
    assert wc._direction({}) == "all"


def test_run_check_degrades_when_offline(monkeypatch):
    def boom(*a, **k):
        raise ConnectionError("offline")

    monkeypatch.setattr("pipeline.src.provider_pc.fetch_sas_token", boom)
    out = wc.run_check([0, 0, 1, 1])
    assert out["status"] == "unavailable" and "offline" in out["reason"]


def test_direction_reads_published_change_class():
    assert wc._direction({"change_class": "increase"}) == "increase"
    assert wc._direction({"change_class": "decrease"}) == "decrease"
