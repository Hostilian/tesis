"""Fetch open-access PDFs for the private reading library.

Literature-review support only. Reads library/selection.json, asks OpenAlex
(and Unpaywall as a fallback) for legal open-access copies, downloads them to a
private folder outside Git, and writes library/manifest.json with status, size,
SHA-256, source URL and licence for every paper. PDFs never go into Git.

Usage (stdlib only):
    python fetch_library.py <private_pdf_dir> [--email you@example.org]

Graceful degradation: a paper that cannot be fetched is recorded with its
status and the reason; the run never stops on one failure. Re-running skips
files that are already present and valid.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / "library"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def get(url: str, timeout: int = 60) -> tuple[int, bytes, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read(), r.geturl()


def openalex(wids: list[str]) -> dict:
    out = {}
    for i in range(0, len(wids), 50):
        chunk = "|".join(wids[i : i + 50])
        url = (
            "https://api.openalex.org/works?filter=openalex:"
            + chunk
            + "&select=id,doi,open_access,best_oa_location,locations&per_page=100"
        )
        _, body, _ = get(url)
        for w in json.loads(body)["results"]:
            out[w["id"].rsplit("/", 1)[-1]] = w
        time.sleep(0.3)
    return out


def candidates(w: dict, doi: str | None, email: str | None) -> list[tuple[str, str]]:
    """Return (url, licence) pairs, best first."""
    urls: list[tuple[str, str]] = []
    best = w.get("best_oa_location") or {}
    if best.get("pdf_url"):
        urls.append((best["pdf_url"], best.get("license") or ""))
    for loc in w.get("locations") or []:
        if loc.get("pdf_url"):
            urls.append((loc["pdf_url"], loc.get("license") or ""))
    if email and doi:
        try:
            _, body, _ = get(f"https://api.unpaywall.org/v2/{urllib.parse.quote(doi)}?email={email}")
            j = json.loads(body)
            for loc in j.get("oa_locations") or []:
                if loc.get("url_for_pdf"):
                    urls.append((loc["url_for_pdf"], loc.get("license") or ""))
        except Exception as e:  # noqa: BLE001
            # Unpaywall is only a fallback: on any error keep the OpenAlex links.
            print(f"  unpaywall lookup failed for {doi}: {type(e).__name__}", file=sys.stderr)
    seen, uniq = set(), []
    for u, lic in urls:
        if u not in seen:
            seen.add(u)
            uniq.append((u, lic))
    return uniq


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf_dir")
    ap.add_argument("--email", default=None, help="for Unpaywall fallback (optional)")
    a = ap.parse_args()
    pdf_dir = Path(a.pdf_dir)
    pdf_dir.mkdir(parents=True, exist_ok=True)
    papers = json.loads((HERE / "selection.json").read_text(encoding="utf-8"))["papers"]
    meta = openalex([p["wid"] for p in papers])
    manifest = []
    for n, p in enumerate(papers, 1):
        w = meta.get(p["wid"], {})
        oa = (w.get("open_access") or {}).get("oa_status", "unknown")
        rec = {"wid": p["wid"], "file": p["file"], "doi": p["doi"], "oa_status": oa,
               "status": "", "source_url": "", "license": "", "bytes": 0, "sha256": ""}
        target = pdf_dir / p["file"]
        if target.exists() and target.read_bytes()[:5] == b"%PDF-":
            data = target.read_bytes()
            rec.update(status="present", bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        else:
            tried = 0
            for url, lic in candidates(w, (p["doi"] or "").replace("https://doi.org/", ""), a.email):
                tried += 1
                try:
                    _, data, final = get(url)
                except Exception as e:  # noqa: BLE001
                    rec["status"] = f"error:{type(e).__name__}"
                    continue
                if data[:5] != b"%PDF-":
                    rec["status"] = "not-a-pdf"
                    continue
                target.write_bytes(data)
                rec.update(status="downloaded", source_url=final.split("?")[0], license=lic,
                           bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
                break
            if not tried:
                rec["status"] = "no-open-copy" if oa == "closed" else "no-pdf-link"
            elif rec["status"] != "downloaded":
                rec["status"] = "failed:" + rec["status"]
        manifest.append(rec)
        print(f"{n:3d}/{len(papers)} {rec['status']:<22} {p['file']}", flush=True)
        time.sleep(0.5)
    (HERE / "manifest.json").write_text(
        json.dumps({"note": "Private PDF library status. PDFs are not in Git. Label: public observation.",
                    "built": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "papers": manifest},
                   indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    ok = sum(1 for r in manifest if r["status"] in ("downloaded", "present"))
    print(f"done: {ok}/{len(manifest)} PDFs in {pdf_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
