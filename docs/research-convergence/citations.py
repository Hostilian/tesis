#!/usr/bin/env python3
"""Bounded, opt-in bibliographic retrieval for the research convergence ledger.

No private data is an input. Credentials are read from the environment, never
included in outputs. A provider-indexed edge is not a full-text verification.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
DOI_PATTERN = re.compile(r"^10\.\d{4,9}/\S+$", re.IGNORECASE)
OPENALEX_ID = re.compile(r"^W\d+$")


def normalize_doi(value):
    """Return a normalized DOI, or None without guessing missing identifiers."""
    if not isinstance(value, str):
        return None
    value = value.strip()
    for prefix in ("https://doi.org/", "http://doi.org/", "doi:"):
        if value.lower().startswith(prefix):
            value = value[len(prefix):]
            break
    return value.lower() if DOI_PATTERN.fullmatch(value) else None


def openalex_id(value):
    value = str(value).rsplit("/", 1)[-1]
    return value if OPENALEX_ID.fullmatch(value) else None


def fetch_json(base, params=None, *, api_key=None, mailto=None):
    """Use only the two known metadata APIs; bounded retries, no secret URLs."""
    if not base.startswith(("https://api.crossref.org/", "https://api.openalex.org/")):
        raise ValueError("unapproved metadata endpoint")
    query = dict(params or {})
    if api_key and base.startswith("https://api.openalex.org/"):
        query["api_key"] = api_key
    if mailto and base.startswith("https://api.crossref.org/"):
        query["mailto"] = mailto
    url = base + ("?" + urlencode(query) if query else "")
    request = Request(url, headers={"User-Agent": "research-convergence/0.1"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=25) as response:
                return json.load(response)
        except HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise RuntimeError(f"metadata HTTP {exc.code}") from None
            try:
                delay = min(30, max(1, int(exc.headers.get("Retry-After", "2"))))
            except ValueError:
                delay = 2 ** (attempt + 1)
        except (URLError, TimeoutError, ValueError):
            if attempt == 2:
                raise RuntimeError("metadata network or JSON error") from None
            delay = 2 ** (attempt + 1)
        time.sleep(delay)
    raise RuntimeError("metadata retry limit")


def crossref_record(message):
    doi = normalize_doi(message.get("DOI"))
    titles = message.get("title") or []
    authors = [
        ", ".join(filter(None, (a.get("family"), a.get("given"))))
        for a in message.get("author", [])
    ]
    date = (message.get("published") or {}).get("date-parts") or []
    return {
        "doi": doi,
        "title": titles[0] if titles else None,
        "authors": [a for a in authors if a],
        "year": date[0][0] if date and date[0] else None,
        "journal": (message.get("container-title") or [None])[0],
        "reference_dois": sorted(
            {
                ref
                for item in message.get("reference", [])
                if (ref := normalize_doi(item.get("DOI")))
            }
        ),
        "reported_reference_count": message.get("references-count"),
        "provider": "Crossref member-deposited metadata",
    }


def openalex_record(item):
    return {
        "id": openalex_id(item.get("id")),
        "doi": normalize_doi(item.get("doi")),
        "title": item.get("title") or item.get("display_name"),
        "year": item.get("publication_year"),
        "is_retracted": item.get("is_retracted"),
        "cited_by_count": item.get("cited_by_count"),
        "reference_ids": sorted(
            {i for raw in item.get("referenced_works", []) if (i := openalex_id(raw))}
        ),
        "provider": "OpenAlex indexed metadata",
    }


def collect(seed, *, request=fetch_json, key=None, mailto=None, pages=1, limit=3):
    """Collect a bounded snapshot. Injectable request for offline tests."""
    result = {
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "metadata and indexed citation edges, not full-text verification",
        "limits": {
            "seed_limit": limit,
            "forward_pages_per_seed": pages,
            "per_page": 50,
            "provider_coverage_incomplete": True,
        },
        "sources": [
            "https://www.crossref.org/documentation/retrieve-metadata/rest-api/",
            "https://help.openalex.org/how-to/api-recipes/",
            "https://help.openalex.org/api/paging/",
        ],
        "records": [],
        "edges": [],
        "issues": [],
    }
    seen = set()

    def edge(origin, target, provider, source):
        identifier = (origin, target, provider)
        if origin and target and origin != target and identifier not in seen:
            seen.add(identifier)
            result["edges"].append({
                "from": origin, "to": target, "provider": provider,
                "source": source, "status": "indexed_reference_not_full_text_verified"
            })

    eligible = [p for p in seed["papers"] if normalize_doi(p.get("url"))]
    for paper in eligible[:limit]:
        doi = normalize_doi(paper["url"])
        node = {"seed_id": paper["id"], "doi": doi}
        cr_url = "https://api.crossref.org/works/" + quote(doi, safe="/")
        try:
            data = request(cr_url, mailto=mailto)["message"]
            meta = crossref_record(data)
            if meta["doi"] != doi:
                raise ValueError("DOI mismatch")
            node["crossref"] = meta
            for ref in meta["reference_dois"]:
                edge(doi, ref, "Crossref", cr_url)
        except (RuntimeError, ValueError, KeyError, TypeError):
            result["issues"].append({"seed": paper["id"], "provider": "Crossref", "status": "lookup_failed_or_mismatch"})
        oa_url = "https://api.openalex.org/works/https://doi.org/" + quote(doi, safe="/")
        try:
            oa = openalex_record(request(oa_url, api_key=key))
            if oa["doi"] != doi or not oa["id"]:
                raise ValueError("OpenAlex mismatch")
            node["openalex"] = oa
            seed_id = oa["id"]
            for ref in oa["reference_ids"]:
                edge(seed_id, ref, "OpenAlex backward", oa_url)
            cursor = "*"
            # OpenAlex currently requires a key for cursor pages beyond page one.
            effective_pages = pages if key else min(pages, 1)
            for _ in range(effective_pages):
                data = request(
                    "https://api.openalex.org/works",
                    {"filter": "cites:" + seed_id, "per_page": 50, "cursor": cursor},
                    api_key=key,
                )
                for item in data.get("results", []):
                    citing = openalex_record(item)
                    if seed_id not in citing["reference_ids"]:
                        result["issues"].append({"seed": paper["id"], "provider": "OpenAlex", "status": "forward_result_reference_not_confirmed", "candidate": citing["id"]})
                        continue
                    edge(citing["id"], seed_id, "OpenAlex forward", "https://api.openalex.org/works?filter=cites:" + seed_id)
                    result["records"].append({"openalex": citing})
                cursor = (data.get("meta") or {}).get("next_cursor")
                if not cursor:
                    break
            if cursor:
                result["issues"].append({"seed": paper["id"], "provider": "OpenAlex", "status": "forward_pagination_incomplete"})
        except (RuntimeError, ValueError, KeyError, TypeError):
            result["issues"].append({"seed": paper["id"], "provider": "OpenAlex", "status": "lookup_or_pagination_failed"})
        result["records"].append(node)
    return result


def self_test():
    seed = {"papers": [{"id": "T01", "url": "https://doi.org/10.1234/Seed"}]}
    assert normalize_doi("DOI:10.1234/Seed") == "10.1234/seed"
    assert normalize_doi("https://example.org/a") is None
    calls = []

    def fixture(url, params=None, **kwargs):
        calls.append(url)
        if "crossref" in url:
            return {"message": {"DOI": "10.1234/SEED", "title": ["Synthetic fixture"],
                    "reference": [{"DOI": "10.1234/REF"}, {"DOI": "10.1234/ref"}]}}
        if "doi.org" in url:
            return {"id": "https://openalex.org/W123", "doi": "https://doi.org/10.1234/seed",
                    "referenced_works": ["https://openalex.org/W456"]}
        return {"results": [
            {"id": "https://openalex.org/W789", "referenced_works": ["https://openalex.org/W123"]},
            {"id": "https://openalex.org/W999", "referenced_works": []}
        ], "meta": {"next_cursor": None}}

    out = collect(seed, request=fixture, limit=1)
    assert len(calls) == 3
    assert len(out["edges"]) == 3
    assert len(out["issues"]) == 1
    assert all(e["status"] == "indexed_reference_not_full_text_verified" for e in out["edges"])
    assert "W999" not in [e["from"] for e in out["edges"]]
    print("Offline citation fixtures passed; no network calls or empirical results.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--fetch", action="store_true", help="explicitly enable public metadata requests")
    parser.add_argument("--limit", type=int, default=3, choices=range(1, 19))
    parser.add_argument("--pages", type=int, default=1, choices=range(1, 6))
    parser.add_argument("--out", type=Path, help="output path outside the tracked repository recommended")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    if not args.fetch:
        if not args.self_test:
            parser.print_help()
        return
    if not args.out:
        parser.error("--fetch requires --out")
    seed = json.loads((ROOT / "ledger.json").read_text(encoding="utf-8"))
    snapshot = collect(seed, key=os.getenv("OPENALEX_API_KEY"), mailto=os.getenv("CROSSREF_MAILTO"), pages=args.pages, limit=args.limit)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.out.with_suffix(args.out.suffix + ".tmp")
    temporary.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(args.out)
    print(f"Metadata snapshot: {len(snapshot['records'])} records, {len(snapshot['edges'])} indexed edges, {len(snapshot['issues'])} issues")


if __name__ == "__main__":
    main()
