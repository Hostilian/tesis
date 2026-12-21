# T19: COS fetch past the DGT 1,000-feature cap

Date: 19 Dec 2026. Repo: Hostilian/tesis, base commit 8280ef0. Nothing was pushed.

## Result

`pipeline/src/reference_cos.fetch_features` now returns every COS polygon for boxes with more than 1,000 matches, and raises `TruncatedFetchError` whenever it cannot show that the result is complete. The Alqueva and Neves-Corvo fetches are byte-identical to the old code (same features, same order), so their COS outputs do not change.

Patch (applies with `git am` on 8280ef0, checked): `T19_cos_fetch/0001-COS-fetch-page-past-the-DGT-1-000-feature-offset-cap.patch`. It touches `pipeline/src/reference_cos.py` and adds `pipeline/tests/test_reference_cos_fetch.py`.

## The problem

The DGT OGC API answers HTTP 429 to any items request with `offset >= 1000` (re-checked today on both collections). The old fetch followed `next` links, so on a box with more than 1,000 polygons it stopped with an `HTTPError`. It did not return a partial list silently, but it could not fetch those boxes at all.

## How it is fixed

- If the first page reports `numberMatched <= 1000`, the box is paged exactly as before: same requests, same order. This covers both published cases.
- Above 1,000 matches, it uses keyset paging on the same bbox: `sortby=ogc_fid`, and for each new chunk a CQL2 filter `ogc_fid > <last key read>` (the server declares `cql2-text` conformance). No request reaches offset 1000.
- Checks that raise `TruncatedFetchError`: each chunk's `numberMatched` must equal the number of features still missing; keys must strictly increase; the final count and the count of unique `ogc_fid` values must both equal the first `numberMatched`; and if there is no `numberMatched`, the result is accepted only if paging ended before the cap.

## Why not split the box into tiles (the T10 workaround)

I tried quadrant tiling first and dropped it. The server's bbox test is not exact near box edges. On sub-boxes small enough to compare directly, it returned polygons up to 8.5 m outside the box and left out some that touch it, and in three of four comparisons on two such sub-boxes, the union of four quadrants differed from the parent query by one polygon, either added or swapped for another (`scripts/semantics.py`). On the Alqueva and Neves-Corvo boxes the two sets matched. On the 1,058-polygon box, the quadrants give 1,060 unique polygons, the same 1,060 that T10's `select_box.py` reported. Keyset paging keeps the server's own answer for the original box.

This does not affect the T10 second box (418 and 461 polygons): it is under the cap, so it was fetched by plain paging.

## Checks

| Check | Result |
|---|---|
| Alqueva, cos2018v4 / cos2025v1 (183 / 193) | old and new JSON identical, same order |
| Neves-Corvo, cos2018v4 / cos2025v1 (230 / 231) | old and new JSON identical, same order |
| Box −7.928, 38.177, −7.814, 38.267: old code | HTTP 429 at offset 1000 |
| Same box, new code | cos2018v4 1,058 = numberMatched; cos2025v1 1,059 = numberMatched; all `ogc_fid` unique; about 36 s each |
| First 1,000 polygons by plain paging vs the new result | all present, identical JSON |
| New offline tests | 9 pass; 7 of them fail on the old code |
| `test_case_study.py`, `test_robustness.py` + new tests | 40 pass |

Evidence: `T19_cos_fetch/live_compare.json`, `T19_cos_fetch/big_crosscheck.json`, scripts in `T19_cos_fetch/scripts/`.

## Limits

- I did not re-run `evaluate-cos` end to end, which needs the local change rasters from a fresh case run. The proof that outputs are unchanged is that the fetch hands identical feature lists to unchanged downstream code.
- Keyset paging relies on `ogc_fid` being an integer key on DGT's side and on the CQL2 filter staying supported. If either changes, the count checks raise an error rather than return a short list.
- If DGT edits a collection while a large fetch is running, the fetch raises. Re-run it.
- The libraries were installed unpinned, as in T10.
