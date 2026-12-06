#!/usr/bin/env python3
"""Citation map for the programme A-E reading list (literature-review support).

Two steps:

  fetch   Query OpenAlex for every DOI in literature.bib: what each paper
          cites (backward), what cites it (forward) and OpenAlex's "related
          works". Writes one compact snapshot JSON.
  render  Turn the snapshot into Markdown tables and an edge list. Works
          offline, so the tables can be rebuilt without new requests.

Every edge is a public observation from the OpenAlex index on the snapshot
date. It is not a check of a paper's own reference list, and it says nothing
about why a paper was cited. Request helpers are reused from
docs/research-convergence/citations.py.

    python docs/research-convergence/literature/tools/citation_map.py fetch
    python docs/research-convergence/literature/tools/citation_map.py render
    python docs/research-convergence/literature/tools/citation_map.py --self-test

Set OPENALEX_API_KEY in the environment if OpenAlex asks for a key. The key is
never written to any output.
"""
from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import time

HERE = Path(__file__).resolve().parent
LIT = HERE.parent
RC = LIT.parent
sys.path.insert(0, str(RC))
from citations import fetch_json, normalize_doi, openalex_id  # noqa: E402

OUT = LIT / "citation-map"
SNAPSHOT = OUT / "openalex_snapshot.json"
API = "https://api.openalex.org/works"
BATCH = 50
WORK_FIELDS = "id,doi,title,publication_year,type,cited_by_count,primary_location,authorships,open_access"
SEED_FIELDS = WORK_FIELDS + ",referenced_works,related_works"

# Extra key papers beyond the ledger's P01-P19 (named by the owner on 6 Dec 2026).
EXTRA_KEY = {
    "Morgado2022drivers": "Land-use drivers in Alentejo (named 6 Dec)",
    "Doll2021almond": "Almond production in Portugal (named 6 Dec; added to the bib that day)",
}
# Ledger papers whose ledger URL is not a DOI, matched to their bib entry by hand.
LEDGER_ALIAS = {"Lanaras2018super": "P12", "Aybar2024comprehensive": "P16 (paper; ledger links the code)"}
# Papers named by the owner that are not yet in literature.bib: looked up by search only.
UNRESOLVED = []  # Doll et al. 2021 was found by an OpenAlex author search on 6 Dec and is now Doll2021almond.
# Words used only to sort candidate papers for reading; not a relevance judgement.
FOCUS_WORDS = [
    "almond", "orchard", "tree crop", "nitrogen", "portugal", "portuguese", "alentejo",
    "alqueva", "iberian", "mediterranean", "sentinel-2", "sentinel 2", "super-resolution",
    "super resolution", "soil organic", "hyperspectral", "change detection", "land use",
    "irrigat", "radiative transfer", "fluorescence", "fusion",
]


# ---------------------------------------------------------------- inputs
def read_bib(path):
    text = Path(path).read_text(encoding="utf-8")
    entries = {}
    for m in re.finditer(r"@(\w+)\{([^,\s]+),(.*?)\n\}", text, re.S):
        body = m.group(3)
        doi = re.search(r"\bdoi\s*=\s*\{([^}]*)\}", body, re.I)
        title = re.search(r"\btitle\s*=\s*\{(.*?)\},?\n", body, re.S)
        entries[m.group(2)] = {
            "doi": normalize_doi(doi.group(1)) if doi else None,
            "title": re.sub(r"[{}\s]+", " ", title.group(1)).strip() if title else "",
        }
    return entries


def read_programmes(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {e["bibtex_id"]: e.get("programme", "") for e in data.get("entries", [])}


def read_ledger(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    out = {}
    for p in data.get("papers", []):
        doi = normalize_doi(p.get("url", ""))
        if doi:
            out[doi] = {"ledger_id": p["id"], "ledger_programme": p.get("program", "")}
    return out


# ---------------------------------------------------------------- fetch
def compact(item):
    loc = item.get("primary_location") or {}
    src = loc.get("source") or {}
    auths = item.get("authorships") or []
    first = (auths[0].get("author") or {}).get("display_name") if auths else None
    return {
        "doi": normalize_doi(item.get("doi") or ""),
        "title": item.get("title") or "",
        "year": item.get("publication_year"),
        "type": item.get("type"),
        "venue": src.get("display_name"),
        "first_author": first,
        "n_authors": len(auths),
        "cited_by": item.get("cited_by_count", 0),
        "oa": (item.get("open_access") or {}).get("is_oa"),
    }


def get(params, key, log, url=API):
    time.sleep(0.12)  # stay well under the polite rate limit
    try:
        return fetch_json(url, params, api_key=key)
    except RuntimeError as exc:
        log.append({"params": {k: v for k, v in params.items() if k != "api_key"}, "error": str(exc)})
        return None


def chunks(seq, n=BATCH):
    seq = list(seq)
    for i in range(0, len(seq), n):
        yield seq[i:i + n]


def fetch(args, request_log):
    key = os.environ.get("OPENALEX_API_KEY") or None
    bib = read_bib(args.bib)
    progs = read_programmes(args.crossref)
    ledger = read_ledger(args.ledger)
    works, seeds = {}, {}
    doi_to_bib = {v["doi"]: k for k, v in bib.items() if v["doi"]}

    # 1. Resolve every bib DOI to an OpenAlex work, with its reference and related lists.
    for group in chunks(doi_to_bib):
        res = get({"filter": "doi:" + "|".join(group), "select": SEED_FIELDS, "per-page": 200}, key, request_log)
        for item in (res or {}).get("results", []):
            wid = openalex_id(item.get("id"))
            doi = normalize_doi(item.get("doi") or "")
            bid = doi_to_bib.get(doi)
            if not wid or not bid:
                continue
            works[wid] = compact(item)
            led = ledger.get(doi, {})
            seeds[bid] = {
                "wid": wid,
                "doi": doi,
                "programme": progs.get(bid, ""),
                "ledger_id": led.get("ledger_id") or LEDGER_ALIAS.get(bid),
                "key_paper": bool(led) or bid in EXTRA_KEY or bid in LEDGER_ALIAS,
                "references": sorted({i for r in item.get("referenced_works", []) if (i := openalex_id(r))}),
                "related": [i for r in item.get("related_works", []) if (i := openalex_id(r))],
                "citing": [],
                "citing_total": item.get("cited_by_count", 0),
            }
    missing = sorted(set(bib) - set(seeds))

    # 2. Forward citations: most-cited first, capped per paper.
    for bid, s in seeds.items():
        cap = args.key_cap if s["key_paper"] else args.other_cap
        page, got = 1, []
        while len(got) < min(cap, s["citing_total"]):
            res = get({"filter": "cites:" + s["wid"], "select": WORK_FIELDS, "sort": "cited_by_count:desc",
                       "per-page": 200, "page": page}, key, request_log)
            batch = (res or {}).get("results", [])
            if not batch:
                break
            for item in batch:
                wid = openalex_id(item.get("id"))
                if wid:
                    works.setdefault(wid, compact(item))
                    got.append(wid)
            page += 1
        s["citing"] = got[:cap]
        # Newest citing papers, asked for separately so heavily cited papers show recent work too.
        s["citing_newest"] = []
        if s["key_paper"] and s["citing_total"]:
            res = get({"filter": "cites:" + s["wid"], "select": WORK_FIELDS, "sort": "publication_date:desc",
                       "per-page": 50}, key, request_log)
            for item in (res or {}).get("results", []):
                wid = openalex_id(item.get("id"))
                if wid:
                    works.setdefault(wid, compact(item))
                    s["citing_newest"].append(wid)

    # 3. Resolve titles for referenced and related works not seen yet.
    need = set()
    for s in seeds.values():
        need.update(s["references"])
        need.update(s["related"])
    need -= set(works)
    for group in chunks(sorted(need)):
        res = get({"filter": "openalex_id:" + "|".join(group), "select": WORK_FIELDS, "per-page": 200}, key, request_log)
        for item in (res or {}).get("results", []):
            wid = openalex_id(item.get("id"))
            if wid:
                works[wid] = compact(item)

    # 4. Look up owner-named papers that are not in the bib yet (candidates only).
    lookups = []
    for u in UNRESOLVED:
        params = {"search": u["search"], "filter": f"publication_year:{u['year']},raw_author_name.search:{u['author_search']}",
                  "select": WORK_FIELDS, "per-page": 10}
        res = get(params, key, request_log)
        lookups.append({"label": u["label"], "query": params,
                        "candidates": [dict(compact(i), wid=openalex_id(i.get("id"))) for i in (res or {}).get("results", [])]})

    return {
        "note": ("OpenAlex index snapshot for literature.bib. Edges are what OpenAlex lists, not checks of "
                 "publisher reference lists. Label: public observation."),
        "retrieved_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "https://api.openalex.org/works",
        "caps": {"forward_key_paper": args.key_cap, "forward_other": args.other_cap},
        "bib_entries": len(bib),
        "bib_not_in_openalex": missing,
        "errors": request_log,
        "owner_named_lookups": lookups,
        "seeds": dict(sorted(seeds.items())),
        "works": dict(sorted(works.items())),
    }


# ---------------------------------------------------------------- render
def focus_hits(title):
    t = (title or "").lower()
    return sorted({w.strip() for w in FOCUS_WORDS if w in t})


def cite(w, wid):
    if not w:
        return f"[{wid}](https://openalex.org/{wid})"
    who = (w.get("first_author") or "?").split()[-1]
    if w.get("n_authors", 1) > 1:
        who += " et al."
    link = f"https://doi.org/{w['doi']}" if w.get("doi") else f"https://openalex.org/{wid}"
    title = (w.get("title") or "").replace("|", "/").strip()
    if len(title) > 110:
        title = title[:107] + "..."
    return f"{who} ({w.get('year') or 'n.d.'}). [{title}]({link})"


def table(rows, header):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return out


def derive(snap):
    seeds, works = snap["seeds"], snap["works"]
    wid_to_bib = {s["wid"]: b for b, s in seeds.items()}
    cited_by_seeds = defaultdict(set)  # work -> seeds that cite it (backward)
    citing_seeds = defaultdict(set)  # work -> seeds it cites (forward)
    for b, s in seeds.items():
        for r in s["references"]:
            cited_by_seeds[r].add(b)
        for c in s["citing"]:
            citing_seeds[c].add(b)
    inset = [(wid_to_bib[c], b) for b, s in seeds.items() for c in s["citing"] if c in wid_to_bib]
    inset += [(b, wid_to_bib[r]) for b, s in seeds.items() for r in s["references"] if r in wid_to_bib]
    inset = sorted(set(inset))
    return wid_to_bib, cited_by_seeds, citing_seeds, inset


def progs_of(s):
    return [p.strip() for p in re.split(r"[,/ ]+", s.get("programme") or "") if p.strip()]


def render(snap, out_dir):
    seeds, works = snap["seeds"], snap["works"]
    wid_to_bib, cited_by_seeds, citing_seeds, inset = derive(snap)
    date = snap["retrieved_at"][:10]
    head = (f"Literature-review support only. Data: [OpenAlex](https://openalex.org/) index, retrieved {snap['retrieved_at']}. "
            "**Label: public observation.** An edge means OpenAlex lists the reference; it is not a check of the paper's "
            "own reference list and says nothing about why the paper was cited. Generated by "
            "`tools/citation_map.py render`; do not edit by hand.\n")
    out_dir.mkdir(parents=True, exist_ok=True)

    # edges.csv for Gephi or similar tools
    with open(out_dir / "edges.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh, lineterminator="\n")
        wr.writerow(["source", "target", "relation", "source_bibtex_id", "target_bibtex_id"])
        for b, s in seeds.items():
            for r in s["references"]:
                wr.writerow([s["wid"], r, "cites", b, wid_to_bib.get(r, "")])
            for c in s["citing"]:
                if c not in wid_to_bib:
                    wr.writerow([c, s["wid"], "cites", "", b])
            for r in s["related"]:
                wr.writerow([s["wid"], r, "related(openalex)", b, wid_to_bib.get(r, "")])

    # Key papers: full backward list, forward top lists, related works.
    key = [b for b, s in seeds.items() if s["key_paper"]]
    key.sort(key=lambda b: (seeds[b]["ledger_id"] or "Z", b))
    lines = [f"# Citation map: key papers ({date})", "", head,
             "Key papers are the ledger's P01–P19 (where they have a DOI) plus the papers the owner named on 6 December 2026. "
             "For each: what it cites (backward), what cites it (forward), and OpenAlex's related works. "
             "Papers already in `literature.bib` are marked **[bib]**.", ""]
    lines.append("## Contents\n")
    for b in key:
        s = seeds[b]
        lines.append(f"- [{s['ledger_id'] or '—'} `{b}`](#{(s['ledger_id'] or b).lower()})")
    lines.append("")
    for b in key:
        s = seeds[b]
        w = works.get(s["wid"], {})
        lines += [f"<a id=\"{(s['ledger_id'] or b).lower()}\"></a>",
                  f"## {s['ledger_id'] or '—'} `{b}` (programme {s['programme']})", "",
                  cite(w, s["wid"]), "",
                  f"OpenAlex [{s['wid']}](https://openalex.org/{s['wid']}). Cites {len(s['references'])} indexed works. "
                  f"Cited by {s['citing_total']} (listed below: {len(s['citing'])}).", ""]
        refs = sorted(s["references"], key=lambda r: -(works.get(r, {}).get("cited_by") or 0))
        lines.append(f"### Backward: what it cites ({len(refs)})\n")
        lines += table([[i + 1, ("**[bib]** " if r in wid_to_bib else "") + cite(works.get(r), r),
                         works.get(r, {}).get("type") or "", works.get(r, {}).get("cited_by", "")]
                        for i, r in enumerate(refs)], ["#", "Work", "Type", "Cited by"])
        lines.append("")
        cit = s["citing"]
        top = sorted(cit, key=lambda c: -(works.get(c, {}).get("cited_by") or 0))[:25]
        recent = (s.get("citing_newest") or sorted(cit, key=lambda c: -(works.get(c, {}).get("year") or 0)))[:15]
        lines.append(f"### Forward: most-cited papers that cite it (top {len(top)} of {s['citing_total']})\n")
        lines += table([[i + 1, ("**[bib]** " if c in wid_to_bib else "") + cite(works.get(c), c),
                         works.get(c, {}).get("cited_by", ""), ", ".join(focus_hits(works.get(c, {}).get("title")))]
                        for i, c in enumerate(top)], ["#", "Work", "Cited by", "Topic words in title"])
        lines.append("")
        lines.append(f"### Forward: newest papers that cite it ({len(recent)})\n")
        lines += table([[i + 1, ("**[bib]** " if c in wid_to_bib else "") + cite(works.get(c), c),
                         ", ".join(focus_hits(works.get(c, {}).get("title")))]
                        for i, c in enumerate(recent)], ["#", "Work", "Topic words in title"])
        lines.append("")
        lines.append("### Related works (OpenAlex similarity, not a citation)\n")
        lines += table([[i + 1, ("**[bib]** " if r in wid_to_bib else "") + cite(works.get(r), r)]
                        for i, r in enumerate(s["related"])], ["#", "Work"])
        lines.append("")
    (out_dir / "KEY-PAPERS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Per-programme summary for every bib entry.
    by_prog = defaultdict(list)
    for b, s in seeds.items():
        for p in progs_of(s) or ["?"]:
            by_prog[p].append(b)
    for p, members in sorted(by_prog.items()):
        mset = set(members)
        lines = [f"# Citation map: programme {p} ({date})", "", head,
                 f"{len(members)} papers from `literature.bib` tagged programme {p}. Full lists for the ledger papers are in "
                 "[KEY-PAPERS.md](KEY-PAPERS.md).", "", "## Every paper in the programme", ""]
        rows = []
        for b in sorted(members, key=lambda x: -(seeds[x]["citing_total"])):
            s = seeds[b]
            out_in = sorted({wid_to_bib[r] for r in s["references"] if r in wid_to_bib})
            in_in = sorted({wid_to_bib[c] for c in s["citing"] if c in wid_to_bib})
            rows.append([f"`{b}`" + (f" ({s['ledger_id']})" if s["ledger_id"] else ""), works.get(s["wid"], {}).get("year", ""),
                         len(s["references"]), s["citing_total"],
                         ", ".join(f"`{x}`" for x in out_in) or "—", ", ".join(f"`{x}`" for x in in_in) or "—"])
        lines += table(rows, ["Paper", "Year", "Cites (indexed)", "Cited by", "Cites these bib papers", "Cited by these bib papers"])
        lines += ["", "## Shared foundations: works cited by two or more papers in this programme", "",
                  "Not yet in `literature.bib` unless marked. Sorted by how many programme papers cite them.", ""]
        found = [(w, len(cited_by_seeds[w] & mset)) for w in cited_by_seeds if len(cited_by_seeds[w] & mset) >= 2]
        found.sort(key=lambda x: (-x[1], -(works.get(x[0], {}).get("cited_by") or 0)))
        lines += table([[i + 1, ("**[bib]** " if w in wid_to_bib else "") + cite(works.get(w), w), n,
                         ", ".join(f"`{x}`" for x in sorted(cited_by_seeds[w] & mset))]
                        for i, (w, n) in enumerate(found[:40])], ["#", "Work", "Cited by n papers", "Which"])
        lines += ["", "## Later papers that build on two or more papers in this programme", "",
                  "Papers that cite at least two programme papers (bibliographic coupling). Reading candidates only.", ""]
        cand = [(w, len(citing_seeds[w] & mset)) for w in citing_seeds
                if len(citing_seeds[w] & mset) >= 2 and w not in wid_to_bib]
        cand.sort(key=lambda x: (-x[1], -len(focus_hits(works.get(x[0], {}).get("title"))), -(works.get(x[0], {}).get("year") or 0)))
        lines += table([[i + 1, cite(works.get(w), w), n, ", ".join(f"`{x}`" for x in sorted(citing_seeds[w] & mset)),
                         ", ".join(focus_hits(works.get(w, {}).get("title")))]
                        for i, (w, n) in enumerate(cand[:40])], ["#", "Work", "Cites n papers", "Which", "Topic words in title"])
        lines.append("")
        (out_dir / f"PROGRAMME-{p}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Datasets, data papers and software that bib papers cite (as typed by OpenAlex).
    data_refs = defaultdict(set)
    for b, s in seeds.items():
        for r in s["references"]:
            if (works.get(r) or {}).get("type") in ("dataset", "data-paper", "software"):
                data_refs[r].add(b)
    lines = [f"# Citation map: datasets and data papers the bib papers cite ({date})", "", head,
             "Works that OpenAlex types as `dataset`, `data-paper` or `software` in the reference lists of bib papers. "
             "OpenAlex types many data descriptions as ordinary articles, so this list is incomplete; the hand-checked "
             "data sources of the key papers are in [../notes/DATA-USED.md](../notes/DATA-USED.md).", ""]
    rows = sorted(data_refs.items(), key=lambda x: (-len(x[1]), (works.get(x[0]) or {}).get("type") or ""))
    lines += table([[i + 1, cite(works.get(w), w), (works.get(w) or {}).get("type"), ", ".join(f"`{x}`" for x in sorted(bs))]
                    for i, (w, bs) in enumerate(rows)], ["#", "Work", "Type", "Cited by"])
    (out_dir / "DATASETS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Cross-programme candidates and the README.
    bridges = [(w, sorted(citing_seeds[w])) for w in citing_seeds if w not in wid_to_bib]
    bridges = [(w, bs, sorted({p for b in bs for p in progs_of(seeds[b])})) for w, bs in bridges]
    bridges = [x for x in bridges if len(x[2]) >= 2]
    bridges.sort(key=lambda x: (-len(x[2]), -len(x[1]), -len(focus_hits(works.get(x[0], {}).get("title"))),
                                -(works.get(x[0], {}).get("year") or 0)))
    lines = [f"# Citation map for the thesis reading list ({date})", "", head,
             "## Files", "",
             "- [KEY-PAPERS.md](KEY-PAPERS.md): P01–P19 and owner-named papers, with full backward lists, top forward lists and related works.",
             "- `PROGRAMME-A.md` … `PROGRAMME-E.md`: every bib paper per programme, links between bib papers, shared foundations, later papers that build on several.",
             "- [DATASETS.md](DATASETS.md): datasets, data papers and software cited by bib papers.",
             "- [edges.csv](edges.csv): all edges (OpenAlex work ids), for Gephi or similar tools.",
             "- [openalex_snapshot.json](openalex_snapshot.json): the raw compact snapshot these tables come from.", "",
             "## Coverage", ""]
    n_ref = sum(len(s["references"]) for s in seeds.values())
    n_cit = sum(len(s["citing"]) for s in seeds.values())
    lines += table([["`literature.bib` entries", snap["bib_entries"]],
                    ["Found in OpenAlex", len(seeds)],
                    ["Not found in OpenAlex", ", ".join(f"`{b}`" for b in snap["bib_not_in_openalex"]) or "none"],
                    ["Backward edges (paper cites work)", n_ref],
                    ["Forward edges listed (capped)", n_cit],
                    ["Forward cap per key paper / other paper", f"{snap['caps']['forward_key_paper']} / {snap['caps']['forward_other']}"],
                    ["Distinct works in the snapshot", len(works)],
                    ["Links between two bib papers", len(inset)],
                    ["Request errors", len(snap["errors"])]], ["Item", "Value"])
    lines += ["", "## Links between papers already in the bib", ""]
    lines += table([[f"`{a}`", f"`{b}`"] for a, b in inset], ["Citing paper", "Cited paper"])
    lines += ["", "## Later papers that cite papers from two or more programmes", "",
              "Reading candidates that connect programmes. Not yet in the bib.", ""]
    lines += table([[i + 1, cite(works.get(w), w), "".join(ps), ", ".join(f"`{b}`" for b in bs),
                     ", ".join(focus_hits(works.get(w, {}).get("title")))]
                    for i, (w, bs, ps) in enumerate(bridges[:50])],
                   ["#", "Work", "Programmes", "Cites", "Topic words in title"])
    lines += ["", "## Owner-named papers not in the bib yet", ""]
    for lk in snap.get("owner_named_lookups", []):
        lines.append(f"**{lk['label']}**: OpenAlex search candidates, none confirmed.\n")
        lines += table([[i + 1, cite(c, c.get("wid")), c.get("venue") or ""] for i, c in enumerate(lk["candidates"])],
                       ["#", "Candidate", "Venue"])
        lines.append("")
    lines += ["## How to rebuild", "",
              "```", "python docs/research-convergence/literature/tools/citation_map.py fetch   # needs internet",
              "python docs/research-convergence/literature/tools/citation_map.py render  # offline", "```", "",
              "The cloud sandbox blocks api.openalex.org, so the fetch step runs in the GitHub workflow "
              "`.github/workflows/citation-map.yml` (manual run), which commits the snapshot back to the branch.", ""]
    (out_dir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- self-test
def self_test():
    snap = {
        "retrieved_at": "2026-01-01T00:00:00Z", "bib_entries": 2, "bib_not_in_openalex": [], "errors": [],
        "caps": {"forward_key_paper": 1, "forward_other": 1}, "owner_named_lookups": [],
        "seeds": {
            "A2020x": {"wid": "W1", "doi": "10.1/a", "programme": "A", "ledger_id": "P01", "key_paper": True,
                       "references": ["W9"], "related": ["W8"], "citing": ["W2", "W5"], "citing_total": 2},
            "B2021y": {"wid": "W2", "doi": "10.1/b", "programme": "B", "ledger_id": None, "key_paper": False,
                       "references": ["W1", "W9"], "related": [], "citing": ["W5"], "citing_total": 1},
        },
        "works": {"W1": {"title": "Almond", "year": 2020}, "W2": {"title": "B", "year": 2021},
                  "W5": {"title": "Sentinel-2 almond nitrogen", "year": 2024, "cited_by": 3},
                  "W9": {"title": "Root", "year": 2000}},
    }
    _, cbs, cs, inset = derive(snap)
    assert inset == [("B2021y", "A2020x")], inset
    assert cbs["W9"] == {"A2020x", "B2021y"} and cs["W5"] == {"A2020x", "B2021y"}
    assert focus_hits("Sentinel-2 almond nitrogen") == ["almond", "nitrogen", "sentinel-2"]
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        render(snap, Path(d))
        text = (Path(d) / "README.md").read_text(encoding="utf-8")
        assert "W5" in text and "AB" in text
    print("self-test passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("step", nargs="?", choices=["fetch", "render", "all"], default="render")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--bib", default=LIT / "literature.bib")
    ap.add_argument("--crossref", default=LIT / "crossref_check.json")
    ap.add_argument("--ledger", default=RC / "ledger.json")
    ap.add_argument("--key-cap", type=int, default=600, help="forward citations kept per key paper")
    ap.add_argument("--other-cap", type=int, default=200, help="forward citations kept per other bib paper")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if args.step in ("fetch", "all"):
        log = []
        snap = fetch(args, log)
        OUT.mkdir(parents=True, exist_ok=True)
        SNAPSHOT.write_text(json.dumps(snap, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        print(f"snapshot: {len(snap['seeds'])} papers, {len(snap['works'])} works, {len(log)} errors")
    if args.step in ("render", "all"):
        render(json.loads(SNAPSHOT.read_text(encoding="utf-8")), OUT)
        print(f"rendered into {OUT}")


if __name__ == "__main__":
    main()
