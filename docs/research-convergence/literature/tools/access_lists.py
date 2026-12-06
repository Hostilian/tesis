"""Sort the papers still missing from the library by how to get them.

Literature-review support only. Reads library/selection.json and
library/manifest.json, applies the publisher access check done in Eren's
Chrome on 6 Dec 2026, and writes:

- library/ACCESS-CHECK-2026-12-06.md  every missing paper with its route
- library/PAYWALLED-FOR-PAUL-2026-12-06.md  request list, all programmes (Eren chose to ask Paul only, 6 Dec)

Usage: python access_lists.py
"""

import json
from pathlib import Path

LIB = Path(__file__).resolve().parent.parent / "library"

# Publisher check, one article page per publisher, opened in Chrome with the
# CZU login active, from a Portuguese connection (b-on IP range).
PUBLISHER = [
    ("10.1016", "Elsevier"), ("10.1078", "Elsevier"), ("10.3390", "MDPI"),
    ("10.1109", "IEEE"), ("10.1007/978", "Springer book"), ("10.1007", "Springer"),
    ("10.1023", "Springer"), ("10.1186", "Springer OA"), ("10.1080", "Taylor & Francis"),
    ("10.1111/j.2517-6161", "Oxford UP"), ("10.1111", "Wiley"), ("10.1002", "Wiley"),
    ("10.2136", "Wiley"), ("10.1038/s41597", "Nature OA"), ("10.1038/s41467", "Nature OA"),
    ("10.1038", "Nature"), ("10.17660", "ISHS"), ("10.1126", "Science"),
    ("10.34133", "Science OA"), ("10.1093", "Oxford UP"), ("10.1145", "ACM"),
    ("10.1017", "Cambridge"), ("10.5194", "Copernicus OA"), ("10.5334", "Ubiquity OA"),
    ("10.5424", "SJAR OA"),
]

# What the check found for each publisher.
ACCESS = {
    "Elsevier": ("get", "CZU subscription (ScienceDirect PDFs opened earlier on 6 Dec). Not re-checked per paper: ScienceDirect put a temporary block on the connection after the scripted check."),
    "Springer": ("get", "Open: Springer journal article showed 'Download PDF', access provided by B-on Portugal."),
    "Wiley": ("get", "Open: full text and PDF shown, no purchase prompt."),
    "ACM": ("get", "Open: ACM Digital Library shows 'Download PDF' (ACM is open access)."),
    "MDPI": ("get", "Open access. MDPI blocks scripted downloads; a normal browser click works."),
    "Springer OA": ("get", "Open access journal: click on the publisher page."),
    "Nature OA": ("get", "Open access: 'Download PDF' shown."),
    "Science OA": ("get", "Open access journal: click on the publisher page."),
    "Copernicus OA": ("get", "Open access journal: click on the publisher page."),
    "Ubiquity OA": ("get", "Open access journal: click on the publisher page."),
    "SJAR OA": ("get", "Open access journal: click on the publisher page."),
    "IEEE": ("ask", "No access: CZU is not an IEEE Xplore customer ('Sign in to Continue Reading'). Universidade de Evora is an IEEE customer."),
    "Taylor & Francis": ("ask", "No access through CZU or b-on IP: page offers 'Purchase'."),
    "Nature": ("ask", "No access through CZU, b-on or the Evora login: the page still offers 'Buy or subscribe'."),
    "Science": ("ask", "No access: Science shows 'NO ACCESS'; neither CZU nor Evora is listed as a Science institution."),
    "Oxford UP": ("ask", "No access through CZU or b-on; the page still offers 'Purchase' after the Evora login."),
    "Cambridge": ("ask", "No access: still 'Get access' after signing in as Universidade de Evora."),
    "ISHS": ("ask", "No access: Acta Horticulturae is sold by ISHS; neither CZU nor b-on covers it."),
    "Springer book": ("ask", "No access: 'Buy chapter' through CZU, b-on and the Evora login; this book is not licensed."),
    "none": ("ask", "No DOI and no open copy found."),
}

# Paper-level exceptions: a free, legal copy from the authors or the venue.
FREE = {
    "10.1109/cvpr.2016.90": "Free on CVF Open Access (openaccess.thecvf.com), the conference's own copy.",
    "10.1109/cvpr.2015.7299156": "Free on CVF Open Access (openaccess.thecvf.com).",
    "10.1109/cvprw.2017.150": "Free on CVF Open Access (openaccess.thecvf.com).",
    "10.1109/jstars.2025.3542220": "IEEE JSTARS is an open access journal: click on the publisher page.",
    "10.1109/tgrs.2025.3572548": "OpenAlex lists an open copy; also on arXiv.",
    "10.1109/tip.2003.819861": "Free reprint on the authors' NYU site (cns.nyu.edu, wang03-reprint.pdf).",
    "10.1007/978-3-319-10593-2_13": "Extended version free on arXiv (1501.00092).",
    "W2964121744": "Free on arXiv (1412.6980).",
    "10.1038/s43017-022-00298-5": "Accepted manuscript free on NSF PAR (par.nsf.gov/servlets/purl/10353250) and NASA NTRS (20220014164).",
    "10.1126/science.1244693": "Free on AAAS Science in the Classroom (scienceintheclassroom.org, science-2013-hansen-850-3.pdf).",
    "10.1017/s0016756820001284": "Open access in the LNEG repository (hdl.handle.net/10400.9/3586).",
    "10.1093/forestry/cpad024": "Open access on Oxford Academic: click 'PDF' on the article page.",
    "W1662323679": "Free on the NASA Technical Reports Server (NTRS).",
}

# Already held as private PDFs (project files thesis-literature/fulltext-private).
HELD = {"W4283693967", "W4405526915", "W4405399379"}
# Verified PDFs on Eren's laptop (read-only check, 6 Dec 15:15 UTC).
_held_file = LIB / "held-2026-12-06.json"
if _held_file.exists():
    HELD |= set(json.loads(_held_file.read_text())["held"])

# Fetched as PDFs on 6 Dec 2026 in Eren's Chrome after he signed in to
# Universidade de Evora (IEEE institutional login). Saved to his Downloads folder.
GOT_EVORA = {
    "10.1109/tgrs.2006.872081", "10.1109/mgrs.2016.2561021", "10.1109/icdm.2008.17",
    "10.1109/jstars.2011.2176468", "10.1109/mgrs.2022.3171836", "10.1109/mgrs.2015.2434351",
    "10.1109/lgrs.2005.857030",
    # Taylor & Francis and Nature, through b-on for Universidade de Evora (OpenAthens).
    "10.1080/0143116031000139863", "10.1080/01431168908903939", "10.1080/07038992.2025.2597003",
    "10.1080/07038992.2014.987376", "10.1080/07038992.2014.945827", "10.1080/01431161.2018.1452075",
    "10.1038/nature20584",
}

# Eren decided on 6 Dec to ask Prof. Quaresma for every locked paper (Saad not asked).
PAUL = {"A", "B", "C", "D", "E"}


def publisher(doi):
    for prefix, name in PUBLISHER:
        if doi.startswith(prefix):
            return name
    return "none"


def rows():
    sel = {p["wid"]: p for p in json.loads((LIB / "selection.json").read_text())["papers"]}
    man = json.loads((LIB / "manifest.json").read_text())["papers"]
    out = []
    for entry in man:
        if entry.get("status") in ("downloaded", "present"):
            continue
        p = sel[entry["wid"]]
        doi = (p.get("doi") or "").replace("https://doi.org/", "").lower()
        pub = publisher(doi)
        route, why = ACCESS[pub]
        key = doi or entry["wid"]
        if entry["wid"] in HELD:
            route, why = "held", "Already held as a verified private PDF."
        elif key in GOT_EVORA:
            route, why = "evora", "Opens through Eren's Universidade de Evora login (PDF fetched on 6 Dec, but Chrome blocked the save as a multiple download): download it by hand."
        elif key in FREE:
            route, why = "free", FREE[key]
        elif route == "ask" and entry.get("status") != "no-open-copy":
            why += " OpenAlex lists a possible free copy, but the automated run could not fetch it: check the DOI page first."
        if doi.endswith("tb02031.x") and route == "ask":
            why = ("Still locked: the Wiley page showed a Download PDF link after the Evora login, "
                   "but Eren's download was blocked on 6 Dec.")
        out.append(dict(wid=entry["wid"], doi=doi, pub=pub, route=route, why=why,
                        prog=p.get("programme") or "?", role=p.get("role"),
                        year=p.get("year"), author=(p.get("first_author") or "").split()[-1:] or [""],
                        title=p["title"], venue=p.get("venue") or ""))
    for r in out:
        r["author"] = r["author"][0]
    order = {"gap": 0, "bib": 1, "new": 2}
    out.sort(key=lambda r: (order.get(r["role"], 3), r["prog"], r["author"]))
    return out


def link(r):
    return f"[{r['doi']}](https://doi.org/{r['doi']})" if r["doi"] else "no DOI"


def table(rs, cols=True):
    lines = ["| Prog | Paper | Year | Venue | DOI | Why |", "|---|---|---|---|---|---|"]
    for r in rs:
        t = r["title"].replace("|", "/")[:110]
        lines.append(f"| {r['prog']} | {r['author']}: {t} | {r['year']} | {r['venue'][:40]} | {link(r)} | {r['why']} |")
    return "\n".join(lines)


def request_list(rs, who, progs, fname):
    mine = [r for r in rs if r["route"] == "ask" and r["prog"] in progs]
    head = f"""# Papers to request: list for {who}

Private. Literature-review support only. Built by `tools/access_lists.py` on 6 Dec 2026.

These {len(mine)} papers (programmes {', '.join(sorted(progs))}) could not be got after every route was tried:
the open-access run (OpenAlex, Unpaywall, publisher links), Eren's CZU login in Chrome, the b-on Portugal
access on his connection, his Universidade de Évora login (institutional and OpenAthens), and a search for
free author or repository copies. The last column says why
each one stays locked. The full check of all {len(rs)} missing papers is in `ACCESS-CHECK-2026-12-06.md`.

"""
    (LIB / fname).write_text(head + table(mine) + "\n", encoding="utf-8", newline="\n")
    return mine


def main():
    rs = rows()
    by = {k: [r for r in rs if r["route"] == k] for k in ("held", "evora", "get", "free", "ask")}
    counts = {}
    for r in rs:
        counts[r["pub"]] = counts.get(r["pub"], 0) + 1
    pub_lines = "\n".join(
        f"| {p} | {n} | {ACCESS[p][0]} | {ACCESS[p][1]} |" for p, n in sorted(counts.items(), key=lambda x: -x[1]))
    doc = f"""# Access check of the {len(rs)} missing papers (6 Dec 2026)

Private. Literature-review support only. Built by `tools/access_lists.py`.

## Why papers stay locked with a university login

A university login opens only the journals that university pays for. Eren's CZU login opened ScienceDirect
(Elsevier) earlier on 6 Dec, and his Portuguese connection gets Springer journals and Wiley through b-on. CZU does not
subscribe to IEEE Xplore, Acta Horticulturae (ISHS), Science, Nature's subscription journals, Taylor & Francis,
Oxford or Cambridge journals as far as this check shows, and no licence covers single Springer book chapters.
Eren's Universidade de Évora login then opened IEEE, Taylor & Francis and Nature (main journal). What is
left needs someone whose library pays for those journals, or the authors themselves.

## Summary

- **{len(by['held'])} papers: already held** as verified private PDFs (laptop check at 15:15 UTC, see `RECONCILE-2026-12-06.md`).
- **{len(by['evora'])} papers: open through the Universidade de Évora login** (IEEE, Taylor & Francis). The PDFs were fetched, but Chrome blocked saving them; download by hand.
- **{len(by['get'])} papers: Eren can download them now** with the CZU login or as open access (Elsevier ones once
  ScienceDirect lifts the temporary block).
- **{len(by['free'])} papers: a free legal copy exists** elsewhere (CVF, arXiv, authors' site, NASA).
- **{len(by['ask'])} papers: still locked.** They are all on the request list for Prof. Paulo Quaresma
  (`PAYWALLED-FOR-PAUL-2026-12-06.md`).

## By publisher

| Publisher | Missing | Route | What the check showed |
|---|---|---|---|
{pub_lines}

## Still locked ({len(by['ask'])})

{table(by['ask'])}

## Open through the Évora login ({len(by['evora'])})

{table(by['evora'])}

## Free copy elsewhere ({len(by['free'])})

{table(by['free'])}

## Download now with CZU or as open access ({len(by['get'])})

{table(by['get'])}
"""
    (LIB / "ACCESS-CHECK-2026-12-06.md").write_text(doc, encoding="utf-8", newline="\n")
    p = request_list(rs, "Prof. Paulo Quaresma", PAUL, "PAYWALLED-FOR-PAUL-2026-12-06.md")
    print(f"missing {len(rs)}: get {len(by['get'])}, free {len(by['free'])}, ask {len(by['ask'])} (Paul {len(p)})")


if __name__ == "__main__":
    main()
