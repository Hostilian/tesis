"""Offline tests for the OpenStreetMap mine-outline reference.

All Overpass responses and rasters here are SYNTHETIC; the one test that reads
the committed Neves-Corvo outline checks only its provenance fields.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from pipeline.src import reference_osm as ro

REPO = Path(__file__).resolve().parents[2]
NEVES_OSM = (
    REPO
    / "pipeline"
    / "case_studies"
    / "reference"
    / "neves_corvo_mine_osm_mine.geojson"
)


def _way(i, tags, ring, closed=True):
    geom = [{"lat": la, "lon": lo} for lo, la in ring]
    nodes = list(range(len(ring)))
    if closed:
        geom.append(geom[0])
        nodes.append(nodes[0])
    return {"type": "way", "id": i, "tags": tags, "nodes": nodes, "geometry": geom}


SQUARE = [(-8.0, 37.5), (-7.99, 37.5), (-7.99, 37.51), (-8.0, 37.51)]


def test_build_query_lists_every_tag_and_orders_bbox_south_west_north_east():
    q = ro.build_query([-8.01, 37.545, -7.925, 37.6])
    assert q.startswith("[out:json]") and q.endswith("out body geom;")
    for k, v in ro.SITE_TAGS + ro.RELATED_TAGS:
        assert f'way["{k}"="{v}"](37.5450,-8.0100,37.6000,-7.9250);' in q
        assert f'relation["{k}"="{v}"]' in q


def test_outline_features_keeps_closed_mine_ways_and_counts_the_rest():
    data = {
        "elements": [
            _way(5, {"landuse": "industrial"}, SQUARE),
            _way(3, {"industrial": "mine", "landuse": "industrial"}, SQUARE),
            _way(7, {"man_made": "spoil_heap"}, SQUARE, closed=False),
            _way(8, {"natural": "water"}, SQUARE),
            {"type": "relation", "id": 9, "tags": {"landuse": "quarry"}},
            {"type": "node", "id": 10, "tags": {"man_made": "mineshaft"}},
        ]
    }
    feats, skipped = ro.outline_features(data)
    assert [f["properties"]["osm_id"] for f in feats] == [3, 5]  # mine_site first
    assert [f["properties"]["role"] for f in feats] == ["mine_site", "mine_related"]
    ring = feats[0]["geometry"]["coordinates"][0]
    assert ring[0] == ring[-1] and len(ring) == 5
    assert skipped == {"relations": 1, "nodes": 1, "unclosed_ways": 1, "other_tags": 1}
    assert ro.select(feats, ("mine_site",)) == [feats[0]]


def test_flag_overlap_counts_and_enrichment():
    flags = np.zeros((10, 10), dtype="uint8")
    outline = np.zeros((10, 10), dtype=bool)
    outline[:2, :] = True  # 20 of 100 pixels
    flags[0, :6] = 1  # 6 increase inside
    flags[5, :4] = 1  # 4 increase outside
    flags[9, :5] = 2  # 5 decrease outside
    valid = np.ones((10, 10), dtype=bool)
    valid[9, 9] = False
    out = ro.flag_overlap(flags, outline, valid, pixel_area_m2=100.0)
    assert out["outline_pixels"] == 20 and out["valid_pixels"] == 99
    assert out["outline_area_ha"] == pytest.approx(0.2)
    inc = out["increase"]
    assert inc["flagged_pixels"] == 10 and inc["flagged_pixels_inside"] == 6
    assert inc["share_of_flags_inside_outline"] == pytest.approx(0.6)
    assert inc["share_of_outline_flagged"] == pytest.approx(0.3)
    assert inc["share_of_rest_of_aoi_flagged"] == pytest.approx(4 / 79)
    assert inc["enrichment"] == pytest.approx(0.6 / (20 / 99))
    dec = out["decrease"]
    assert dec["flagged_pixels_inside"] == 0 and dec["enrichment"] == 0.0


def test_flag_overlap_with_empty_outline_returns_none_shares():
    flags = np.ones((4, 4), dtype="uint8")
    out = ro.flag_overlap(flags, np.zeros((4, 4), bool), np.ones((4, 4), bool), 100.0)
    assert out["outline_pixels"] == 0
    assert out["increase"]["share_of_outline_flagged"] is None
    assert out["increase"]["enrichment"] is None


def test_mask_agreement():
    a = np.array([1, 1, 1, 0, 0], bool)
    b = np.array([0, 1, 1, 1, 0], bool)
    r = ro.mask_agreement(a, b)
    assert r["pixels_both"] == 2 and r["jaccard"] == pytest.approx(0.5)
    assert r["share_of_a_inside_b"] == pytest.approx(2 / 3)


def test_aoi_centring_offsets_and_margins_in_metres():
    from shapely.geometry import box

    from pipeline.src.reference_osm import to_grid_geoms

    aoi = [-8.01, 37.545, -7.925, 37.6]
    crs = "EPSG:32629"
    # an outline built around the AOI centre must have ~0 offset and equal margins
    cx, cy = (aoi[0] + aoi[2]) / 2, (aoi[1] + aoi[3]) / 2
    centred = {
        "type": "Feature",
        "geometry": box(
            cx - 0.005, cy - 0.005, cx + 0.005, cy + 0.005
        ).__geo_interface__,
    }
    (g,) = to_grid_geoms([centred], crs)
    r = ro.aoi_centring(aoi, [g], crs, point_wgs84=(cx, cy))
    assert abs(r["centroid_offset_m"]) < 15
    assert r["outline_share_inside_aoi"] == pytest.approx(1.0)
    assert r["margin_west_m"] == pytest.approx(r["margin_east_m"], abs=30)
    assert r["reference_point_inside_outline"] is True
    # an outline crossing the east edge gets a negative east margin
    edge = {
        "type": "Feature",
        "geometry": box(-7.93, 37.57, -7.92, 37.58).__geo_interface__,
    }
    (g2,) = to_grid_geoms([edge], crs)
    r2 = ro.aoi_centring(aoi, [g2], crs)
    assert r2["margin_east_m"] < 0 and 0 < r2["outline_share_inside_aoi"] < 1
    assert r2["centroid_offset_east_m"] > 3000


def test_rasterize_geoms_uses_pixel_centres():
    from affine import Affine
    from shapely.geometry import box
    from types import SimpleNamespace

    grid = SimpleNamespace(transform=Affine(10, 0, 0, 0, -10, 100), width=10, height=10)
    m = ro.rasterize_geoms([box(0, 80, 20, 100)], grid)  # top-left 2x2 pixels
    assert m.sum() == 4 and m[:2, :2].all()
    m2 = ro.rasterize_geoms([box(0, 94, 4, 100)], grid)  # misses the pixel centre
    assert m2.sum() == 0
    assert ro.rasterize_geoms([], grid).sum() == 0


@pytest.mark.skipif(not NEVES_OSM.exists(), reason="reference file not present")
def test_committed_neves_outline_carries_provenance_and_licence():
    d = json.loads(NEVES_OSM.read_text(encoding="utf-8"))
    src = d["source"]
    assert d["data_status"] == "public_observation"
    assert d["license"].startswith("ODbL") and "OpenStreetMap" in d["attribution"]
    assert src["http_status"] == 200 and len(src["response_sha256"]) == 64
    assert src["query"] == ro.build_query(src["query_bbox_wgs84"])
    roles = [f["properties"]["role"] for f in d["features"]]
    assert roles.count("mine_site") >= 1
    assert all(f["geometry"]["type"] == "Polygon" for f in d["features"])
