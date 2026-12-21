# Reference check, 21 Dec 2026 (T12)

Scope: `thesis/latex/references.bib` (50 entries) and `docs/research-convergence/literature/literature.bib` (144 entries).

Method: `python -I thesis/tools/check_dois.py <bib> out.json` (Crossref title match, similarity ≥ 0.8 = OK). Crossref returned HTTP 429 (rate limit) for some lookups in the first run. Those DOIs were re-queried by a separate script with a 5 to 30 second backoff, up to 6 tries. The retried rows are marked `retried` in the JSON. The checker itself was not changed.

## Results

| Bib file | Entries | With DOI | Resolved and OK | Explained | Unexplained |
|---|---|---|---|---|---|
| thesis/latex/references.bib | 50 | 34 | 32 | 2 (title form) | 0 |
| docs/research-convergence/literature/literature.bib | 144 | 144 | 144 | 0 | 0 |

Non-DOI entries in the thesis bib (16): web portals, standards, regulations, books and reports. Crossref does not index them, so the DOI check does not apply. Their URLs and ISBNs were checked separately (see below).

- Web portals and datasets (R202, R204, R205, R248 arXiv link, R249, R250, R254): URL only.
- Regulations and reports (R256, R257, R258, R268): official URL or no URL.
- Books and older reports (R212, R214, R219, R220): ISBN or institution, no DOI.

## The 16 entries without DOI (URL and ISBN check, 21 Dec 2026)

Full rows in `nodoi_check.csv`.

- **Reachable (URL returns 200 or 202):** R202, R204, R248, R249, R250, R268. R257 returns 202, so check it in a browser.
- **Blocked from the script (403):** R205, R254. Check in a browser; not confirmed.
- **ISBN only (checksum valid, no online record found):** R201, R212, R214, R220. Open Library was not reachable and Crossref's ISBN filter has no record for these, so they stay unverified.
- **No URL and no ISBN:** R219 (NASA SP-351), R256 (EU regulation), R258 (CZU guidelines). These need a source added to the entry. Marked unverified, not dropped.

Nothing was changed in the bib. Eren or the supervisor should add the missing links before submission.

## The two flagged DOIs (both correct)

- **R239**, `10.1145/1541880.1541882`. Checker status: CHECK, similarity 0.77. Crossref title is "Anomaly detection"; the bib adds "A survey". Authors (Chandola, Banerjee, Kumar), journal (ACM Computing Surveys) and year (2009) match. Verdict: the bib title is the full title; the DOI is correct.
- **R244**, `10.1145/335191.335388`. Checker status: MISMATCH, similarity 0.12. Crossref title is "LOF". Authors (Breunig, Kriegel, Ng, Sander), venue (SIGMOD 2000) and year match. Verdict: the DOI is correct; the short Crossref title is a known feature of that record.

Neither needs a bib change. Chapter text that cites them can keep the bib title.

## Files

- `out.json`: thesis bib results (50 rows, with `review` notes on R239, R244 and the non-DOI rows).
- `out_literature.json`: literature.bib results (144 rows, all OK after retry).

## Not done

- No reference was added, removed or edited in this pass.
- Non-DOI entries were checked only for a reachable URL and a valid ISBN checksum, not for the content of each source.
- Crossref checks title and year only; it does not confirm page numbers or volumes.
