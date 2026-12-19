"""Offline tests for the COS OGC API fetch (pipeline/src/reference_cos.fetch_features).

A fake server mimics the DGT OGC API - Features behaviour seen on 19 Dec 2026:
``numberMatched`` on every page, ``next`` links with offset/limit, HTTP 429
for any request with offset >= 1000, ``sortby`` and a CQL2 ``ogc_fid > N``
filter. Features are synthetic squares (data_status: synthetic_demonstration).
"""

from __future__ import annotations

import random
from typing import Any
from urllib.parse import parse_qs, urlencode, urlparse

import pytest
import requests

from pipeline.src import reference_cos as rc


class FakeResponse:
    def __init__(self, status: int, payload: dict[str, Any]):
        self.status_code = status
        self._payload = payload

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code} Client Error")

    def json(self) -> dict[str, Any]:
        return self._payload


def square(fid: int, x: float, y: float, size: float) -> dict[str, Any]:
    ring = [[x, y], [x + size, y], [x + size, y + size], [x, y + size], [x, y]]
    return {
        "type": "Feature",
        "id": fid,
        "geometry": {"type": "Polygon", "coordinates": [ring]},
        "properties": {"ogc_fid": fid, "id": fid, "cos18v4_n4_c": "2.2.3.1"},
        "_bbox": (x, y, x + size, y + size),
    }


def grid_features(n_side: int, size: float = 0.01) -> list[dict[str, Any]]:
    return [
        square(i * n_side + j, j * size, i * size, size)
        for i in range(n_side)
        for j in range(n_side)
    ]


class FakeServer:
    """Answers GET requests like the DGT items endpoint."""

    def __init__(
        self,
        features: list[dict[str, Any]],
        max_offset: int = 1000,
        report_matched: bool = True,
        drop_from_page: int | None = None,
        honour_filter: bool = True,
        grow_after_calls: int | None = None,
    ):
        self.features = features
        self.max_offset = max_offset
        self.report_matched = report_matched
        self.drop_from_page = drop_from_page
        self.honour_filter = honour_filter
        self.grow_after_calls = grow_after_calls
        self.calls: list[dict[str, str]] = []

    def get(self, url: str, params: dict[str, Any] | None = None, timeout: int = 0):
        q = {k: v[0] for k, v in parse_qs(urlparse(url).query).items()}
        if params:
            q.update({k: str(v) for k, v in params.items()})
        self.calls.append(q)
        if (
            self.grow_after_calls is not None
            and len(self.calls) > self.grow_after_calls
        ):
            self.features = self.features + [
                square(10**6 + len(self.calls), 0.001, 0.001, 0.001)
            ]
        offset, limit = int(q.get("offset", 0)), int(q["limit"])
        if offset >= self.max_offset:
            return FakeResponse(429, {})
        bx0, by0, bx1, by1 = (float(v) for v in q["bbox"].split(","))
        hits = [
            f
            for f in self.features
            if f["_bbox"][0] <= bx1
            and f["_bbox"][2] >= bx0
            and f["_bbox"][1] <= by1
            and f["_bbox"][3] >= by0
        ]
        if q.get("sortby"):
            hits = sorted(hits, key=lambda f: f["properties"][q["sortby"].lstrip("+")])
        if q.get("filter") and self.honour_filter:
            prop, op, val = q["filter"].split()
            assert op == ">" and q.get("filter-lang") == "cql2-text"
            hits = [f for f in hits if f["properties"][prop] > int(val)]
        page = hits[offset : offset + limit]
        if self.drop_from_page is not None and offset == 0 and page:
            page = page[: -self.drop_from_page]
        links = []
        if offset + limit < len(hits):
            links.append(
                {
                    "rel": "next",
                    "href": f"{rc.OGC_API}/x/items?"
                    + urlencode(dict(q, offset=offset + limit)),
                }
            )
        payload: dict[str, Any] = {
            "type": "FeatureCollection",
            "features": page,
            "numberReturned": len(page),
            "links": links,
        }
        if self.report_matched:
            payload["numberMatched"] = len(hits)
        return FakeResponse(200, payload)


@pytest.fixture
def serve(monkeypatch):
    def _install(server: FakeServer) -> FakeServer:
        monkeypatch.setattr(requests, "get", server.get)
        return server

    return _install


def test_small_query_pages_as_before(serve):
    feats = grid_features(30)  # 900 features, under the cap
    random.Random(0).shuffle(feats)
    server = serve(FakeServer(feats))
    out = rc.fetch_features("cos2018v4", (0.0, 0.0, 0.3, 0.3), page_size=500)
    assert [f["id"] for f in out] == [f["id"] for f in feats]  # server order kept
    assert len(server.calls) == 2  # offsets 0 and 500
    assert not any("sortby" in c or "filter" in c for c in server.calls)


def test_query_over_offset_cap_uses_keyset_paging(serve):
    feats = grid_features(50)  # 2,500 features
    random.Random(1).shuffle(feats)  # server order is not key order
    server = serve(FakeServer(feats))
    out = rc.fetch_features("cos2018v4", (0.0, 0.0, 0.5, 0.5), page_size=500)
    keys = [f["properties"]["ogc_fid"] for f in out]
    assert keys == sorted(f["properties"]["ogc_fid"] for f in feats)
    assert all(int(c.get("offset", 0)) < 1000 for c in server.calls)
    assert all(c["bbox"] == "0.000000,0.000000,0.500000,0.500000" for c in server.calls)
    assert sum(1 for c in server.calls if "filter" in c) >= 2


def test_keyset_paging_with_uneven_pages(serve):
    server = serve(FakeServer(grid_features(40)))  # 1,600 features
    out = rc.fetch_features("cos2018v4", (0.0, 0.0, 0.4, 0.4), page_size=300)
    assert len(out) == len({f["id"] for f in out}) == 1600
    assert max(int(c.get("offset", 0)) for c in server.calls) < 1000


def test_bbox_subset_over_cap(serve):
    feats = grid_features(60)  # 3,600 features, box selects part of them
    out_ids = {
        f["id"] for f in feats if f["_bbox"][0] <= 0.355 and f["_bbox"][1] <= 0.405
    }
    serve(FakeServer(feats))
    out = rc.fetch_features("cos2018v4", (0.0, 0.0, 0.355, 0.405))
    assert {f["id"] for f in out} == out_ids and len(out) == len(out_ids) > 1000


def test_server_ignoring_filter_fails_loudly(serve):
    serve(FakeServer(grid_features(40), honour_filter=False))
    with pytest.raises(rc.TruncatedFetchError, match="expected"):
        rc.fetch_features("cos2018v4", (0.0, 0.0, 0.4, 0.4))


def test_collection_changing_while_reading_fails_loudly(serve):
    serve(FakeServer(grid_features(40), grow_after_calls=3))
    with pytest.raises(rc.TruncatedFetchError):
        rc.fetch_features("cos2018v4", (0.0, 0.0, 0.4, 0.4))


def test_missing_number_matched_fails_loudly_at_cap(serve):
    serve(FakeServer(grid_features(40), report_matched=False))
    with pytest.raises(rc.TruncatedFetchError, match="truncated"):
        rc.fetch_features("cos2018v4", (0.0, 0.0, 0.4, 0.4), page_size=500)


def test_missing_number_matched_below_cap_still_works(serve):
    serve(FakeServer(grid_features(20), report_matched=False))
    out = rc.fetch_features("cos2018v4", (0.0, 0.0, 0.2, 0.2), page_size=500)
    assert len(out) == 400


def test_short_page_is_detected(serve):
    serve(FakeServer(grid_features(20), drop_from_page=3))
    with pytest.raises(rc.TruncatedFetchError, match="matched 400"):
        rc.fetch_features("cos2018v4", (0.0, 0.0, 0.2, 0.2), page_size=500)
