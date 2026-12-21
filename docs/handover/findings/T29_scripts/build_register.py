"""Build the T29 evidence register from the T01-T28 handover outputs.

Usage:  python -I build_register.py /mnt/project-files  <out_csv>

Each row names one key number, its label, the task, the data file it comes from,
the command and commit of the run that produced it, and its status (current,
superseded, conflict, context, open). The script adds the SHA-256 of the data
file and checks that the value really occurs in that file:

  json_path given  -> value read at that path and compared after rounding
  json/csv/log     -> any numeric leaf/cell that rounds to the value
  .md / .txt       -> value text found in the file (commas ignored)

A "check" of "path" or "leaf" means the number was found in the data file.
"text" means it was found only as text in a report. "NOT FOUND" means the
register value could not be located in the named file; those rows need a look.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
from pathlib import Path

C0 = "8280ef033b0c95391578a110bb89f0f680596de6"

# task -> (report file, command, commit of the run)
TASKS = {
    "T01": ("sentinel-handover/T01_result.md",
            "python pipeline/run_case_study.py run pipeline/case_studies/alqueva_olive.json; python pipeline/verify_independent.py pipeline/case_studies/alqueva_olive.json",
            C0),
    "T02": ("sensitivity-T02-T08-T09/T02_result.md",
            "python -I scripts/run_tasks.py tesis out (T02 stage)", C0),
    "T03": ("sentinel-handover/T03_result.md", "python3 scripts/t03.py <repo> <outdir>", C0),
    "T04": ("sentinel-handover/T04_result.md", "python3 scripts/t04.py <repo> <outdir>", C0),
    "T05": ("sentinel-handover/T05_result.md", "REPO=<tesis> python -I T05-T07_scripts/t05_t07.py <outdir>", C0),
    "T06": ("sentinel-handover/T06_result.md", "REPO=<tesis> python -I T05-T07_scripts/t05_t07.py <outdir>", C0),
    "T07": ("sentinel-handover/T07_result.md", "REPO=<tesis> python -I T05-T07_scripts/t05_t07.py <outdir>", C0),
    "T08": ("sensitivity-T02-T08-T09/T08_result.md", "python -I scripts/run_tasks.py tesis out (T08 stages)", C0),
    "T09": ("sensitivity-T02-T08-T09/T09_result.md", "python -I scripts/run_tasks.py tesis out (T09 stage)", C0),
    "T10": ("sentinel-handover/T10_second_box.md",
            "python pipeline/run_case_study.py run pipeline/case_studies/alentejo_box2.json; python pipeline/run_case_study.py evaluate-cos pipeline/case_studies/alentejo_box2.json",
            C0 + " (code_dirty: untracked alentejo_box2.json config)"),
    "T11": ("sentinel-handover/T11_neves_corvo.md",
            "python pipeline/run_case_study.py run pipeline/case_studies/neves_corvo_mine.json; python pipeline/verify_independent.py pipeline/case_studies/neves_corvo_mine.json",
            C0),
    "T12": ("sentinel-handover/T12_result.md", "reading of Quintela 2025 PDF (web-reading tool); T12_data consistency script", C0 + " (repo numbers only)"),
    "T13": ("sentinel-handover/T13_result.md", "python3 -I T13_data/crossref_check.py T13_data/crossref_raw.json <doi> ...", "n/a (no repo code)"),
    "T14": ("thesis-materials/T14/T14_result.md", "python3 -I thesis/tools/check_dois.py thesis/latex/references.bib out.json (2 runs, merged)", C0),
    "T15b": ("sentinel-handover/T15_bootstrap_fix/T15_result.md",
             "python pipeline/run_robustness.py <command from each published manifest>",
             "7d81b52 (local, = 8280ef0 + T15 patch 0001; not pushed)"),
    "T15t": ("sentinel-handover/T15_threshold_robustness.md", "REPO=<tesis> python -I T15_threshold_scripts/t15.py <outdir>", C0),
    "T16": ("sentinel-handover/T16_result.md", "python -I T16_scripts/T16_make_sample.py ndvi_mask.npz <outdir> --seed 20261219", C0 + " (mask source)"),
    "T17": ("sentinel-handover/T17_appendix_check.md", "manual comparison of appendices with repo files (git ls-files, grep, JSON reads)", C0),
    "T18": ("sentinel-handover/T18_result.md",
            "run_case_study.py run; evaluate-cos; run_robustness.py <manifest command>; verify_independent.py",
            "38006f8 (local, = 8280ef0 + T18 patch 0001; not pushed)"),
    "T19": ("sentinel-handover/T19_result.md", "T19_cos_fetch/scripts/compare_cases.py, big.py, semantics.py", "8280ef0 + T19 patch (not pushed)"),
    "T20": ("sentinel-handover/T20_result.md", "python -I T20_scripts/t20.py <repo> out; python -I T20_scripts/plot_t20.py out", C0),
    "T21": ("sentinel-handover/T21_result.md", "python -I T21_data/scripts/fetch.py <repo> <out>; python -I T21_data/scripts/analyse.py <repo> <out>", C0),
    "T22": ("sentinel-handover/T22_result.md",
            "docker run (pinned image) run_case_study.py run + verify_independent.py, both cases",
            "8280ef0 + T22 patches; manifests record commit 'unknown' (apt/git step removed in sandbox)"),
    "T23": ("sentinel-handover/T23_result.md", "sh T23_scripts/fetch_pc_crops.sh <crops>; python -I T23_scripts/t23.py <repo> <outdir> <crops>", C0),
    "T24": ("sentinel-handover/T24_result.md",
            "run_case_study.py run; evaluate-cos; run_robustness.py <manifest command>; verify_independent.py (both cases)",
            "27dc233 (local; tree 20fde07 = 8280ef0 + T24_combined/0001-0006; re-checked by T29 with git am)"),
    "T25": ("sentinel-handover/T25_result.md", "python -I T25_scripts/t25.py <repo> out; summarise.py out; plot_t25.py out", C0),
    "T26": ("sentinel-handover/T26_result.md", "python -I T26_scripts/t26.py <outdir>", C0),
    "T27": ("sentinel-handover/T27_result.md", "python3 -I T27_scripts/t27.py T20_patch_trajectories.csv T27_edia_vs_t20.csv", "n/a (EDIA PDFs, no repo code)"),
    "T28": ("sentinel-handover/T28_result.md", "T28_scripts/audit_browser.py; manual reading of docs/case-study/*", C0),
    "PUB": ("sentinel-handover/T29_data/published_8280ef0/", "git show 8280ef0:docs/case-study/data/<case>/<file> (published file)", C0),
    "T24tree": ("sentinel-handover/T24_result.md",
                "git am T24_combined/0*.patch on 8280ef0, then read docs/case-study/data/<case>/<file>",
                "tree 20fde07 (8280ef0 + T24_combined 0001-0006)"),
}

OBS = "observation-derived result"
PUB = "public observation"
UNV = "unverified"

SH = "sentinel-handover/"
PA = SH + "T29_data/published_8280ef0/alqueva_olive/"
PN = SH + "T29_data/published_8280ef0/neves_corvo_mine/"
NA = SH + "T29_data/t24_tree_20fde07/alqueva_olive/"
NN = SH + "T29_data/t24_tree_20fde07/neves_corvo_mine/"
SENS = "sensitivity-T02-T08-T09/"

# (task, case, quantity, value, unit, label, status, superseded_by, conflict_group, data_file, json_path, note)
R = [
    # ---------------- Alqueva main result: published, reproduced, regenerated ----------------
    ("PUB", "Alqueva", "threshold (control_p99 on config grid)", "0.3", "NDVI", OBS, "current", "", "", PA + "results.json", "threshold.value", "Published value; unchanged by every later fix."),
    ("PUB", "Alqueva", "control p99 |dNDVI| (water included)", "0.2803", "NDVI", OBS, "superseded", "E022 (0.2776) if T24 merged", "C01", PA + "results.json", "index_summary.abs_delta_control_p99", "Same threshold either way."),
    ("PUB", "Alqueva", "increase area, patches >= 1 ha", "2260.19", "ha", OBS, "current", "", "", PA + "results.json", "change.increase_area_ha", ""),
    ("PUB", "Alqueva", "decrease area, patches >= 1 ha", "372.39", "ha", OBS, "current", "", "", PA + "results.json", "change.decrease_area_ha", ""),
    ("PUB", "Alqueva", "increase patches >= 1 ha", "182", "count", OBS, "current", "", "", PA + "results.json", "change.increase_patches.patches_ge_min", ""),
    ("PUB", "Alqueva", "decrease patches >= 1 ha", "26", "count", OBS, "current", "", "", PA + "results.json", "change.decrease_patches.patches_ge_min", ""),
    ("PUB", "Alqueva", "increase share of joint-valid pixels", "0.2206", "fraction", OBS, "current", "", "", PA + "results.json", "change.increase_share_of_valid", "Quoted as 22.1 % on the page."),
    ("PUB", "Alqueva", "joint valid pixels, main pair", "1024579", "px", OBS, "current", "", "", PA + "results.json", "coverage.joint_valid_pixels_main", ""),
    ("PUB", "Alqueva", "grid area", "102.6168", "km2", OBS, "current", "", "", PA + "results.json", "aoi.area_km2", "1014 x 1012 px at 10 m."),
    ("PUB", "Alqueva", "control flagged share at threshold (before patch filter)", "0.008581", "fraction", OBS, "superseded", "E023 (0.008411) if T24 merged", "C02", PA + "results.json", "change.control_flagged_share_at_threshold", "0.86 % on the page."),
    ("PUB", "Alqueva", "water pixels excluded from change (either date)", "11235", "px", OBS, "current", "", "", PA + "results.json", "change.water_pixels_either_date", ""),
    ("PUB", "Alqueva", "raw median dNDVI, main pair", "0.0693", "NDVI", OBS, "current", "", "", PA + "results.json", "delta_centering.raw_median_delta_main", "No centring in this case."),
    ("PUB", "Alqueva", "increase pixels stable within 2025 (May vs Aug)", "164322", "px", UNV, "current", "", "", PA + "results.json", "seasonal_split.stable_within_year", "of 225,906 with a valid May date (72.7 %); repo labels this split unverified_interpretation."),
    ("PUB", "Alqueva", "COS pixel F1, new permanent crop", "0.570", "F1", OBS, "current", "", "C06", PA + "reference_cos.json", "", "P 0.807, R 0.441; TP 105,497."),
    ("PUB", "Alqueva", "COS pixel TP", "105497", "px", OBS, "current", "", "C06", PA + "reference_cos.json", "", "T05/T15 rasterised GeoJSON gives 105,494."),
    ("PUB", "Alqueva", "COS polygon F1 (147 units)", "0.387", "F1", OBS, "current", "", "", PA + "reference_cos.json", "", "P 0.857, R 0.250; 24 reference-positive polygons, one polygon moves F1 by about 0.05 (T09)."),
    ("T01", "Alqueva", "increase area, fresh CLI re-run", "2260.19", "ha", OBS, "current", "", "", SH + "T01_data/results.json", "change.increase_area_ha", "Exact match; Python 3.13 / pyproj 3.8.0."),
    ("T01", "Alqueva", "decrease area, fresh CLI re-run", "372.39", "ha", OBS, "current", "", "", SH + "T01_data/results.json", "change.decrease_area_ha", ""),
    ("T01", "Alqueva", "independent check all_match", "true", "bool", OBS, "current", "", "", SH + "T01_data/independent_check.json", "all_match", ""),
    ("T22", "Alqueva", "increase area, pinned container re-run", "2260.19", "ha", OBS, "current", "", "", SH + "T22_container/rerun_outputs/alqueva_olive/results.json", "change.increase_area_ha", "Python 3.12.5, env = published manifest; 0 diffs in 8 JSON files."),
    ("T24tree", "Alqueva", "threshold after T15+T18+T19+T22", "0.3", "NDVI", OBS, "current", "", "C01", NA + "results.json", "threshold.value", "Unchanged."),
    ("T24tree", "Alqueva", "control p99 |dNDVI|, SCL water excluded", "0.2776", "NDVI", OBS, "current (if T24 merged)", "", "C01", NA + "results.json", "index_summary.abs_delta_control_p99", "Replaces 0.2803; 11,480 control water px dropped. Same value as T08 SCL{4,5} and T15 R7."),
    ("T24tree", "Alqueva", "control flagged share at threshold, water excluded", "0.008411", "fraction", OBS, "current (if T24 merged)", "", "C02", NA + "results.json", "change.control_flagged_share_at_threshold", "0.841 %; replaces 0.858 %. Same as T08 SCL{4,5}."),
    ("T24tree", "Alqueva", "control water pixels excluded", "11480", "px", OBS, "current (if T24 merged)", "", "", NA + "results.json", "coverage.control_water_pixels_excluded", ""),
    ("T24tree", "Alqueva", "increase area after combined fixes", "2260.19", "ha", OBS, "current", "", "", NA + "results.json", "change.increase_area_ha", ""),
    ("T24tree", "Alqueva", "decrease area after combined fixes", "372.39", "ha", OBS, "current", "", "", NA + "results.json", "change.decrease_area_ha", ""),
    # ---------------- Alqueva robustness: second pair, bootstrap ----------------
    ("PUB", "Alqueva", "second pair threshold", "0.4", "NDVI", OBS, "superseded", "E034 (0.30)", "C03", PA + "robustness.json", "date_pairs.second_pair.threshold.value", "Water in control p99 lifted it into the 0.40 bin (T18)."),
    ("PUB", "Alqueva", "second pair control p99", "0.3279", "NDVI", OBS, "superseded", "E035 (0.2952)", "C03", PA + "robustness.json", "date_pairs.second_pair.abs_delta_control_p99", ""),
    ("PUB", "Alqueva", "second pair increase area", "1181.24", "ha", OBS, "superseded", "E036 (2,238.60 ha)", "C03", PA + "robustness.json", "date_pairs.second_pair.increase_area_ha", "Do not quote."),
    ("PUB", "Alqueva", "second pair decrease area", "301.31", "ha", OBS, "superseded", "E037 (374.52 ha)", "C03", PA + "robustness.json", "date_pairs.second_pair.decrease_area_ha", ""),
    ("PUB", "Alqueva", "second pair COS pixel F1 at 0.40", "0.346", "F1", OBS, "superseded", "E038 (0.563)", "C03", PA + "robustness.json", "", ""),
    ("PUB", "Alqueva", "second pair COS polygon F1 at 0.40", "0.214", "F1", OBS, "superseded", "E039 (0.438)", "C03", PA + "robustness.json", "", ""),
    ("T18", "Alqueva", "second pair increase overlap with main pair (Jaccard), old", "0.513", "Jaccard", OBS, "superseded", "E040 (0.922)", "C03", SH + "T18_result.md", "", ""),
    ("T24tree", "Alqueva", "second pair threshold, water excluded", "0.3", "NDVI", OBS, "current (if T24 merged)", "", "C03", NA + "robustness.json", "date_pairs.second_pair.threshold.value", ""),
    ("T24tree", "Alqueva", "second pair control p99, water excluded", "0.2952", "NDVI", OBS, "current (if T24 merged)", "", "C03", NA + "robustness.json", "date_pairs.second_pair.abs_delta_control_p99", ""),
    ("T24tree", "Alqueva", "second pair increase area", "2238.6", "ha", OBS, "current (if T24 merged)", "", "C03", NA + "robustness.json", "date_pairs.second_pair.increase_area_ha", "Within 1 % of the main pair."),
    ("T24tree", "Alqueva", "second pair decrease area", "374.52", "ha", OBS, "current (if T24 merged)", "", "C03", NA + "robustness.json", "date_pairs.second_pair.decrease_area_ha", ""),
    ("T24tree", "Alqueva", "second pair COS pixel F1", "0.563", "F1", OBS, "current (if T24 merged)", "", "C03", NA + "robustness.json", "", "Already a side row in the published file at 0.30."),
    ("T24tree", "Alqueva", "second pair COS polygon F1", "0.438", "F1", OBS, "current (if T24 merged)", "", "C03", NA + "robustness.json", "", ""),
    ("T18", "Alqueva", "second pair Jaccard with main pair, water excluded", "0.922", "Jaccard", OBS, "current (if T24 merged)", "", "C03", SH + "T18_result.md", "", "T24 reports the same value."),
    ("T15b", "Alqueva", "pixel bootstrap F1 95% CI width, 250 m blocks (1,327 units)", "0.065", "F1", OBS, "current", "", "C05", SH + "T15_bootstrap_fix/alqueva_robustness.json", "", "Seed 20261126, 1,000 iterations."),
    ("T15b", "Alqueva", "pixel bootstrap F1 95% CI width, 500 m blocks (386 units)", "0.111", "F1", OBS, "current", "", "C05", SH + "T15_bootstrap_fix/alqueva_robustness.json", "", ""),
    ("T15b", "Alqueva", "pixel bootstrap F1 95% CI width, 1,000 m blocks (117 units)", "0.180", "F1", OBS, "current", "", "C05,C07", SH + "T15_bootstrap_fix/alqueva_robustness.json", "", "1,000 m is the interval T15 recommends quoting."),
    ("T15b", "Alqueva", "pixel bootstrap F1 95% CI width, 2,000 m blocks (36 units)", "0.250", "F1", OBS, "current", "", "C05", SH + "T15_bootstrap_fix/alqueva_robustness.json", "", "Width does not level off; too few units for a reliable percentile CI."),
    # ---------------- Threshold sweeps and rules (Alqueva) ----------------
    ("T02", "Alqueva", "first 0.01-grid threshold with control share < 1 %", "0.29", "NDVI", OBS, "context", "", "C19", SENS + "T02_threshold_sweep.csv", "", "Same rule on a 0.01 grid picks 0.29: +97.2 ha increase (+4.3 %)."),
    ("T02", "Alqueva", "increase area at t = 0.29", "2357.39", "ha", OBS, "context", "", "C19", SENS + "T02_threshold_sweep.csv", "", ""),
    ("T02", "Alqueva", "increase area at t = 0.40", "1091.24", "ha", OBS, "context", "", "C04", SENS + "T02_threshold_sweep.csv", "", "Same as T15 R5/R8/R9 and T18 mirror pair (all snap to 0.40)."),
    ("T02", "Alqueva", "increase area at t = 0.20", "3131.06", "ha", OBS, "context", "", "C19", SENS + "T02_threshold_sweep.csv", "", "Same as T15 R2b/R2c."),
    ("T02", "Alqueva", "increase area loss per 0.01 step, 0.25-0.35", "84-115", "ha", OBS, "context", "", "C19", SENS + "T02_result.md", "", "No plateau: area is a direct function of t."),
    ("T05", "Alqueva", "share of control-pair flags in block 23", "0.483", "fraction", OBS, "current", "", "C19", SH + "T15_threshold_rules.csv", "", "Block 23 flags are COS 2.1.1.1 annual crop (T15)."),
    ("T05", "Alqueva", "control p99 without block 23", "0.2387", "NDVI", OBS, "context", "", "C19", SH + "T15_threshold_rules.csv", "", "Snaps to 0.25 instead of 0.30 (only 1 of 121 folds)."),
    ("T15t", "Alqueva", "increase area at t = 0.25 (block 23 out)", "2731.99", "ha", OBS, "context", "", "C19", SH + "T15_threshold_rules.csv", "", "Pixel F1 0.643, polygon F1 0.529."),
    ("T05", "Alqueva", "COS F1-optimal threshold", "0.11", "NDVI", OBS, "context", "", "C19", SH + "T05_result.md", "", "F1 0.748 there; F1 rises as t falls, so F1 cannot pick the rule (T15)."),
    ("T05", "Alqueva", "COS pixel F1 at F1-optimal threshold", "0.748", "F1", OBS, "context", "", "C19", SH + "T05_result.md", "", ""),
    ("T15t", "Alqueva", "block-bootstrap p99 95% interval", "0.176-0.455", "NDVI", OBS, "current", "", "C19", SH + "T15_threshold_robustness.md", "", "2,000 reps, seed 1."),
    ("T15t", "Alqueva", "block-bootstrap replicates snapping to 0.30", "694", "of 2000", OBS, "current", "", "C19", SH + "T15_threshold_run.json", "", "35 %; 0.40 in 497, above grid in 227."),
    ("T15t", "Alqueva", "2018 mirror control pair p99 (water included)", "0.4146", "NDVI", OBS, "superseded", "E058 (0.3169, t 0.40)", "C04", SH + "T15_threshold_rules.csv", "", "Above the grid: resolve_threshold raises at 8280ef0."),
    ("T18", "Alqueva", "2018 mirror control pair p99, water excluded", "0.3169", "NDVI", OBS, "current (if T24 merged)", "", "C04", SH + "T15_threshold_rules.csv", "", "Threshold 0.40, increase 1,091.24 ha (= T15 R8). Pair-choice spread remains."),
    ("T15t", "Alqueva", "control p99 range over 7 eligible control pairs (water incl.)", "0.157-0.415", "NDVI", OBS, "current", "", "C19", SH + "T15_threshold_robustness.md", "", "Snaps 0.20 to above grid; 0.15-0.40 without water."),
    # ---------------- Index / mask / MMU / composites ----------------
    ("T03", "Alqueva", "kappa vs NDVI, BSI (change/no change)", "0.7587", "kappa", OBS, "current", "", "", SH + "T03_indices.csv", "", ""),
    ("T03", "Alqueva", "kappa vs NDVI, NDWI", "0.756", "kappa", OBS, "current", "", "", SH + "T03_indices.csv", "", ""),
    ("T03", "Alqueva", "kappa vs NDVI, SAVI", "0.6206", "kappa", OBS, "current", "", "", SH + "T03_indices.csv", "", ""),
    ("T03", "Alqueva", "kappa vs NDVI, EVI", "0.2231", "kappa", OBS, "current", "", "", SH + "T03_indices.csv", "", "0.43 at exact p99; grid snap 0.308 -> 0.40 drives much of the gap."),
    ("T03", "Alqueva", "EVI increase area at grid threshold 0.40", "187.43", "ha", OBS, "current", "", "", SH + "T03_indices.csv", "", "No index reproduces 2,260 ha."),
    ("T04", "Alqueva", "S1 VH IoU with NDVI flags, unfiltered", "0.2923", "IoU", OBS, "current", "", "C16", SH + "T04_run.json", "", "Chance IoU 0.1474; context only. Not comparable with repo extra_checks S1 (other pair, VV, fixed 3 dB)."),
    ("T04", "Alqueva", "S1 VH IoU with NDVI flags, 5x5 boxcar", "0.3755", "IoU", OBS, "current", "", "C16", SH + "T04_run.json", "", ""),
    ("T08", "Alqueva", "increase area, SCL {4,5,6,7}", "2260.89", "ha", OBS, "current", "", "", SENS + "T08_masks.csv", "", "+0.70 ha; SCL set does not drive the result."),
    ("T08", "Alqueva", "increase area, median August composite", "2208.92", "ha", OBS, "current", "", "", SENS + "T08_masks.csv", "", "-2.3 %; pixel F1 0.5532. One 2018 composite scene is PB 02.08."),
    ("T09", "Alqueva", "increase area, MMU 0.5 ha (COS MMU)", "2288.18", "ha", OBS, "current", "", "", SENS + "T09_mmu.csv", "", "+1.2 %; polygon F1 0.4375."),
    ("T09", "Alqueva", "increase area, MMU 5 ha", "2033.23", "ha", OBS, "current", "", "", SENS + "T09_mmu.csv", "", "-10 %."),
    # ---------------- Uncertainty and nulls ----------------
    ("T05", "Alqueva", "pooled blocked F1 (threshold re-derived without held-out block)", "0.5704", "F1", OBS, "current", "", "C06", SH + "T05_blocked_cv.json", "", "vs 0.5700 in-sample."),
    ("T05", "Alqueva", "block-bootstrap 95% CI of pooled F1 (117 blocks)", "0.479-0.655", "F1", OBS, "current", "", "C07", SH + "T05_result.md", "", "117 COS-evaluable 1 km blocks; T06 uses all 121 grid blocks."),
    ("T06", "Alqueva", "increase area, 1 km block bootstrap p2.5", "1816.7", "ha", OBS, "current", "", "C07", SH + "T06_bootstrap.json", "", "121 blocks, 2,000 reps, seed 1. Covers sampling over one AOI, not classification error."),
    ("T06", "Alqueva", "increase area, 1 km block bootstrap p97.5", "2707.8", "ha", OBS, "current", "", "C07", SH + "T06_bootstrap.json", "", ""),
    ("T06", "Alqueva", "decrease area, 1 km block bootstrap p2.5", "190.8", "ha", OBS, "current", "", "C07", SH + "T06_bootstrap.json", "", ""),
    ("T06", "Alqueva", "decrease area, 1 km block bootstrap p97.5", "589.7", "ha", OBS, "current", "", "C07", SH + "T06_bootstrap.json", "", ""),
    ("T07", "Alqueva", "observed flagged share after patch filter", "25.69", "%", OBS, "current", "", "C02", SH + "T07_null.json", "", ""),
    ("T07", "Alqueva", "null 1: control-pair flagged share after patch filter", "0.72", "%", OBS, "not comparable", "", "C02", SH + "T07_null.json", "", "After the 1 ha filter; the 0.86 % / 0.84 % figures are before it. Not independent of the threshold rule."),
    ("T07", "Alqueva", "null 2: within-block permutation mean flagged share", "15.66", "%", OBS, "current", "", "", SH + "T07_null.json", "", "200 reps; observed share above all (p = 1/201). Block permutation, not a pixel p-value."),
    # ---------------- Second box ----------------
    ("T10", "Box 2", "threshold (control_p99)", "0.15", "NDVI", OBS, "current", "", "", SH + "T10_data/results.json", "threshold.value", "p99 0.1363; Alqueva 0.30."),
    ("T10", "Box 2", "increase area", "1696.8", "ha", OBS, "current", "", "", SH + "T10_data/results.json", "change.increase_area_ha", ""),
    ("T10", "Box 2", "decrease area", "928.17", "ha", OBS, "current", "", "", SH + "T10_data/results.json", "change.decrease_area_ha", ""),
    ("T10", "Box 2", "COS pixel F1, new permanent crop", "0.684", "F1", OBS, "current", "", "", SH + "T10_second_box.md", "", "P 0.744, R 0.633. Lower threshold may explain part (not isolated)."),
    ("T10", "Box 2", "COS polygon F1 (386 units)", "0.727", "F1", OBS, "current", "", "", SH + "T10_second_box.md", "", ""),
    ("T10", "Box 2", "COS2018 permanent-crop share of box", "0.1961", "fraction", PUB, "current", "", "", SH + "T10_data/T10_candidate_scores.json", "", "Computed from the public COS map (pre-registered selection rule)."),
    ("T10", "Box 2", "polygons in 1,060-feature test box (quadrant split)", "1060", "count", OBS, "superseded", "E141 (1,058, T19 keyset)", "C10", SH + "T10_second_box.md", "", "Quadrant tiling adds edge polygons; T19 shows the server's own count."),
    # ---------------- Neves-Corvo ----------------
    ("PUB", "Neves-Corvo", "threshold (control_p99, centred)", "0.05", "BSI", OBS, "current", "", "C20", PN + "results.json", "threshold.value", "p99 0.0492, 0.0008 below the 0.05 step."),
    ("PUB", "Neves-Corvo", "control p99 |dBSI| (centred)", "0.0492", "BSI", OBS, "current", "", "C20", PN + "results.json", "index_summary.abs_delta_control_p99", "Unchanged by T18 (water not excluded in this case)."),
    ("PUB", "Neves-Corvo", "increase area, patches >= 1 ha", "326.99", "ha", OBS, "current", "", "", PN + "results.json", "change.increase_area_ha", "Median-centred delta; not a raw BSI rise (T21, T25)."),
    ("PUB", "Neves-Corvo", "decrease area, patches >= 1 ha", "284.22", "ha", OBS, "current", "", "", PN + "results.json", "change.decrease_area_ha", ""),
    ("PUB", "Neves-Corvo", "raw median dBSI removed by centring", "-0.0540", "BSI", OBS, "current", "", "C09,C15", PN + "results.json", "delta_centering.raw_median_delta_main", "Value for the published 2025-08-21 scene."),
    ("PUB", "Neves-Corvo", "control flagged share at threshold", "0.00966", "fraction", OBS, "current", "", "", PN + "results.json", "change.control_flagged_share_at_threshold", ""),
    ("PUB", "Neves-Corvo", "grid area", "47.12", "km2", OBS, "current", "", "", PN + "results.json", "aoi.area_km2", "760 x 620 px."),
    ("PUB", "Neves-Corvo", "mine-state F1 (COS2025 1.6.x vs BSI increase)", "0.493", "F1", OBS, "current", "", "C14", PN + "robustness.json", "", "P 0.529, R 0.461, TP 17,299. Concentration in mapped mine land, NOT detection of new mining."),
    ("PUB", "Neves-Corvo", "new mining flagged as increase", "0.046", "fraction", OBS, "current", "", "C14", PN + "reference_cos.json", "", "41.2 % flagged as decrease; 23.0 ha of new mining."),
    ("PUB", "Neves-Corvo", "new mining flagged as decrease", "0.412", "fraction", OBS, "current", "", "C14", PN + "reference_cos.json", "", ""),
    ("T11", "Neves-Corvo", "independent check all_match (fresh re-run)", "true", "bool", OBS, "current", "", "", SH + "T11_data/independent_check.json", "all_match", ""),
    ("T11", "Neves-Corvo", "share of increase flags in COS mining land", "52.9", "%", OBS, "current", "", "", SH + "T11_neves_corvo.md", "", "Copied from published reference_cos.json, not regenerated in T11."),
    ("T24tree", "Neves-Corvo", "increase area after combined fixes", "326.99", "ha", OBS, "current", "", "", NN + "results.json", "change.increase_area_ha", "Unchanged."),
    ("T24tree", "Neves-Corvo", "second pair threshold", "0.075", "BSI", OBS, "current", "", "C20", NN + "robustness.json", "date_pairs.second_pair.threshold.value", "Control 2025-08-03 -> 08-26 = 23 days (T17 E-3); p99 0.0516."),
    ("PUB", "Neves-Corvo", "pixel bootstrap F1 95% CI, 500 m (208 units)", "0.390-0.566", "F1", OBS, "current", "", "C05", PN + "robustness.json", "", "Differs from 1,000 m: the 'identical' reading in the research report was wrong (only the point estimate is equal)."),
    ("PUB", "Neves-Corvo", "pixel bootstrap F1 95% CI, 1,000 m (56 units)", "0.325-0.589", "F1", OBS, "current", "", "C05", PN + "robustness.json", "", ""),
    ("T24tree", "Neves-Corvo", "pixel bootstrap F1 95% CI width, 250 m (775 units)", "0.113", "F1", OBS, "current (if T24 merged)", "", "C05", NN + "robustness.json", "bootstrap.block_size_curve[0].f1_ci_width", "New in T15 patch; identical in T24."),
    ("T24tree", "Neves-Corvo", "pixel bootstrap F1 95% CI width, 2,000 m (16 units)", "0.299", "F1", OBS, "current (if T24 merged)", "", "C05", NN + "robustness.json", "bootstrap.block_size_curve[3].f1_ci_width", "2 undefined iterations."),
    ("T21", "Neves-Corvo", "Landsat raw median dBSI", "-0.0547", "BSI", OBS, "current", "", "C15", SH + "T21_data/T21_results.json", "", "S2 -0.0540: same scene-wide drop."),
    ("T21", "Neves-Corvo", "S2 uncentred decrease area", "2546", "ha", OBS, "current", "", "C15", SH + "T21_data/T21_results.json", "", "Unfiltered; 2,356 ha in >= 1 ha patches (= T26 C2). Direction gap with Landsat = centring only."),
    ("T21", "Neves-Corvo", "S2 uncentred increase area", "116", "ha", OBS, "current", "", "C15", SH + "T21_data/T21_results.json", "", "81 ha in >= 1 ha patches."),
    ("T21", "Neves-Corvo", "Landsat vs S2 centred-delta sign agreement (30 m)", "83", "%", OBS, "current", "", "C15", SH + "T21_data/T21_results.json", "", "r 0.78."),
    ("T25", "Neves-Corvo", "box median dBSI 2025 (rule scene 2025-08-13)", "-0.044", "BSI", OBS, "current", "", "C09", SH + "T25_result.md", "", "Published 08-21 scene gives -0.0540; every year 2019-2025 below 2018."),
    ("T25", "Neves-Corvo", "increase-19 patch area (mine)", "178.3", "ha", OBS, "current", "", "", SH + "T25_patch_trajectories.csv", "", "55 % of increase area; raw delta never > 0.05; crosses only in 2025 after centring."),
    ("T25", "Neves-Corvo", "increase area never crossing +0.05 raw (any year)", "224.9", "ha", OBS, "current", "", "C15", SH + "T25_result.md", "", "69 % of increase area."),
    ("T26", "Neves-Corvo", "leave-one-block-out folds staying at 0.05", "56", "of 56", OBS, "current", "", "C20", SH + "T26_lobo_folds.csv", "", "Can only move upward; highest fold 0.0497."),
    ("T26", "Neves-Corvo", "block-bootstrap replicates snapping to 0.075", "819", "of 2000", OBS, "current", "", "C20", SH + "T26_run.json", "", "41 %; at 0.075 increase falls to 129.66 ha and mine F1 to 0.367."),
    ("T26", "Neves-Corvo", "increase area at 0.075", "129.66", "ha", OBS, "context", "", "C20", SH + "T26_threshold_rules.csv", "", ""),
    ("T26", "Neves-Corvo", "share of control flags inside COS 1.6.x", "66", "%", OBS, "current", "", "", SH + "T26_run.json", "", "Block 38 is 78 % SCL water; 34 % of control flags are water."),
    ("T26", "Neves-Corvo", "2018 mirror pair threshold (water incl.)", "0.1", "BSI", OBS, "context", "", "C20", SH + "T26_threshold_rules.csv", "", "Increase 85.58 ha."),
    # ---------------- Provider / offsets ----------------
    ("T23", "Alqueva", "increase area with PC 2018 (PB 02.12) instead of ES (05.00)", "2255.52", "ha", OBS, "current", "", "", SH + "T23_data/T23_run.json", "", "-4.67 ha (-0.21 %); equals published interop pipeline_like_flag."),
    ("T23", "Alqueva", "increase area if BOA offset ignored on 2025 (error variant)", "597.97", "ha", OBS, "context", "", "", SH + "T23_data/T23_run.json", "", "Counterfactual error, not a result."),
    ("T23", "Alqueva", "increase area if ES offset applied twice (error variant)", "3332.71", "ha", OBS, "context", "", "", SH + "T23_data/T23_run.json", "", "Counterfactual error; COS F1 rises to 0.69, so F1 is no check on radiometry."),
    # ---------------- Time series and context ----------------
    ("T20", "Alqueva", "share of increase area crossed +0.30 by 2021", "67", "%", OBS, "current", "", "C08", SH + "T20_result.md", "", "1,508 ha; rule scenes 2018-08-13 / 2025-08-13 (not the published ends)."),
    ("T20", "Alqueva", "persistent increase area", "1821.6", "ha", OBS, "current", "", "C08", SH + "T20_result.md", "", "1,879.0 ha with the published ends."),
    ("T20", "Alqueva", "increase-92 patch area (annual crop, high every August)", "208.5", "ha", OBS, "current", "", "", SH + "T20_patch_trajectories.csv", "", "Largest patch; COS 2.1.1.1 both years."),
    ("T20", "Alqueva", "rasterised increase patch pixels", "227566", "px", OBS, "not comparable", "", "C18", SH + "T20_result.md", "", "Published 226,019 px; edge rasterisation difference."),
    ("T27", "EFMA (Alqueva scheme)", "EDIA permanent crops 2018", "59172", "ha", PUB, "context", "", "C11", SH + "T27_edia_vs_t20.csv", "", "Official statistic, context only; machine-read, no PDF hash yet."),
    ("T27", "EFMA (Alqueva scheme)", "EDIA permanent crops 2025", "98162", "ha", PUB, "context", "", "C11", SH + "T27_edia_vs_t20.csv", "", "Same in 2022-2025 editions."),
    ("T27", "EFMA (Alqueva scheme)", "EDIA permanent crops 2018, 2021-edition series", "64378", "ha", PUB, "superseded", "E124 (59,172, 2022-2025 editions)", "C11", SH + "T27_edia_vs_t20.csv", "", "Older series; year alignment and reason for revision unverified."),
    # ---------------- Accuracy design ----------------
    ("T16", "Alqueva", "Olofsson sample size at SE(OA) 0.02", "345", "points", OBS, "current", "", "C22", SH + "T16_design.json", "", "Planning value from conjectured user's accuracies."),
    ("T16", "Alqueva", "sample size used (75/75/200)", "350", "points", OBS, "open", "", "C22", SH + "T16_design.json", "", "Sheet unlabelled; buffer-stratum choice still open."),
    ("T16", "Alqueva", "planned 95% CI on adjusted increase area", "410", "+/- ha", UNV, "open", "", "", SH + "T16_result.md", "", "Conjectured, not a result."),
    ("T16", "n/a", "Olofsson 2014 example deforestation area (estimator self-test)", "21158", "ha", PUB, "current", "", "", SH + "T16_result.md", "", "+/- 6,158 ha; reproduces the published example."),
    # ---------------- Literature ----------------
    ("T12", "Literature", "Quintela 2025 F1 vs COS 2018, olive (Table 6)", "0.60", "F1", PUB, "context", "", "C17", SH + "T12_result.md", "", "Only unit-comparable figure with our pixel F1 0.570; static class vs transition. Check against PDF."),
    ("T12", "Literature", "Quintela 2025 overall accuracy (Table 3)", "0.91", "OA", PUB, "context", "", "C17", SH + "T12_result.md", "", "Point-based; not comparable."),
    ("T12", "Literature", "Quintela kappa derived from Table 4", "0.836", "kappa", UNV, "context", "", "", SH + "T12_result.md", "", "Derived by us; the paper reports no kappa."),
    ("T13", "Literature", "papers in COS/CORINE baseline table", "10", "count", PUB, "current", "", "", SH + "T13_baseline_papers.csv", "", "Rows 1-5 direct, 6-10 partial; all DOIs Crossref-resolved."),
    ("T14", "Thesis bib", "DOIs resolved on Crossref", "34", "of 34", OBS, "current", "", "", "thesis-materials/T14/T14_refcheck.json", "", "16 entries without DOI unverified; 2 flags are false positives."),
    # ---------------- Code / reproducibility facts ----------------
    ("T15b", "Repo", "test suite with T15 patch", "868", "passed", OBS, "superseded", "E138 (884)", "C13", SH + "T15_bootstrap_fix/T15_result.md", "", ""),
    ("T18", "Repo", "test suite with T18 patch", "872", "passed", OBS, "superseded", "E138 (884)", "C13", SH + "T18_result.md", "", ""),
    ("T24", "Repo", "test suite with combined series", "884", "passed", OBS, "current (if T24 merged)", "", "C13", SH + "T24_result.md", "", "2 skipped; Python 3.12.5 hashed env."),
    ("T22", "Repo", "offline container tests", "703", "passed", OBS, "not comparable", "", "C13", SH + "T22_result.md", "", "Offline subset (--network none), 1 skipped. offline_run_summary.md records PASS but not the count."),
    ("T22", "Repo", "packages in hash lock", "47", "count", OBS, "current", "", "", SH + "T22_result.md", "", "1,128 hashes."),
    ("T19", "Repo", "COS polygons in >1,000 test box, keyset paging (cos2018v4)", "1058", "count", OBS, "current", "", "C10", SH + "T19_result.md", "", "= server numberMatched; cos2025v1 1,059."),
    ("T28", "Repo", "published run runtime in manifest, Alqueva", "684", "s", PUB, "conflict", "", "C12", PA + "manifest.json", "", "REPRODUCE.md says about 2 min; re-runs here 12-21 s."),
    ("T28", "Repo", "published run runtime in manifest, Neves-Corvo", "464", "s", PUB, "conflict", "", "C12", PN + "manifest.json", "", ""),
    ("T17", "Repo", "tracked files at HEAD 8280ef0", "434", "files", PUB, "conflict", "", "C21", SH + "T17_appendix_check.md", "", "Appendix A says 313 (true at 57e2a2a)."),
    ("T17", "Repo", "workflows at HEAD", "10", "count", PUB, "conflict", "", "C21", SH + "T17_appendix_check.md", "", "Appendix A says 9."),
]

CONFLICTS = {
    "C01": "Alqueva control p99: 0.2803 at 8280ef0 vs 0.2776 once SCL water is excluded (T18/T24). Threshold 0.30 in both. Use 0.2776 only if the T24 series is merged.",
    "C02": "Alqueva control flagged share: 0.858 % (published) vs 0.841 % (T18/T24) are before the patch filter; T07's 0.72 % is after it. Different definitions, not a disagreement.",
    "C03": "Alqueva second date pair: published 0.40 / 1,181.24 ha / F1 0.346 / polygon 0.214 / Jaccard 0.513 are superseded by 0.30 / 2,238.60 ha / 0.563 / 0.438 / 0.922 (T18, reproduced in T24).",
    "C04": "2018 mirror control pair: p99 0.4146 makes resolve_threshold raise at 8280ef0 (T15 R4); with water excluded p99 0.3169 -> 0.40 and 1,091.24 ha (T18 = T15 R8 = T02 at 0.40).",
    "C05": "Neves bootstrap: 500 m and 1,000 m were never identical (208 vs 56 units, different CIs); only the point estimate is shared. Two-size table superseded by the 250-2,000 m curve (T15 patch, T24).",
    "C06": "COS pixel counts from the repo's saved GeoJSON differ from reference_cos.json by a few pixels (TP 105,494 vs 105,497); F1 0.570005 vs 0.569997. Polygon scores identical.",
    "C07": "Block counts: 121 grid blocks (T06, T15 threshold) vs 117 COS-evaluable blocks (T05 F1 bootstrap, T15/T24 Alqueva 1 km units). Different unit sets, both correct.",
    "C08": "Scene rule: the stated mid-August rule picks 2025-08-13 (and 2018-08-13 on 29SNC), not the published 2018-08-18 / 2025-08-21 (T20, T25, T28 N-4). T20/T25 series use the rule scenes.",
    "C09": "Neves scene-wide shift: -0.0540 with the published 2025-08-21 scene vs -0.044 with the rule's 2025-08-13 scene. Scene-dependent, not an error.",
    "C10": "DGT >1,000 polygon box: 1,060 by T10 quadrant split vs 1,058 by T19 keyset paging (= server numberMatched). T10 workaround superseded; T10 chosen box unaffected (418/461).",
    "C11": "EDIA permanent crops: the 2021-edition series (2018 = 64,378 ha) is superseded by the 2022-2025 series (2018 = 59,172 ha).",
    "C12": "Run time and date claims: REPRODUCE.md 'about 2 minutes' vs manifest 684 s / 464 s vs 12-21 s re-runs; USABILITY_TEST 'runs of 2026-11-26' vs manifests completed 2026-11-30.",
    "C13": "Test counts grow with each patch: 868 (T15) -> 872 (T18) -> 884 (T24, current). T22's 703 is the offline container subset.",
    "C14": "Neves F1 0.493 measures concentration of BSI-increase flags in COS2025 mine land, not detection of new mining (new mining: 4.6 % increase, 41.2 % decrease).",
    "C15": "Neves direction: centred S2 leans increase, uncentred Landsat leans decrease; both sensors agree once treated alike (T21). The mine increase exists only after centring (T25).",
    "C16": "Sentinel-1: T04 closest-date pair (VV+VH, share-matched) vs repo extra_checks (2018-08-30 / 2025-08-29, VV, 3 dB). Not comparable.",
    "C17": "Quintela 0.60 vs our 0.570: only Table 6 (area-based) is unit-comparable; the targets differ (static class vs transition). Context, not a ranking.",
    "C18": "Patches rasterised back to the grid give slightly different pixel counts (T20 227,566 vs 226,019; T25 33,363 / 28,909 px vs 326.99 / 284.22 ha).",
    "C19": "Alqueva threshold spread: 0.30 published; 0.29 on a 0.01 grid; 0.25 without block 23; 0.20-0.40+ across control pairs; COS F1 peaks at 0.11. Sensitivity, not a conflict.",
    "C20": "Neves threshold fragility: p99 0.0492 sits just under 0.05; 41 % of block-bootstrap reps and the 2018 pairs give 0.075-0.10.",
    "C21": "Appendix A counts (313 files, 9 workflows, 18 test files) are true at 57e2a2a, not at HEAD 8280ef0 (434, 10, 28).",
    "C22": "Sample size: eq. 13 gives 345; 350 was used (rounded up). Not a conflict.",
}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def decimals(s: str) -> int:
    return len(s.split(".")[1]) if "." in s else 0


def num_match(leaf, target: str) -> bool:
    try:
        x = float(leaf)
        t = float(target)
    except (TypeError, ValueError):
        return False
    if math.isnan(x):
        return False
    d = decimals(target)
    for v in (x, x * 100):
        if abs(round(v, d) - t) < 10 ** (-d) / 2 + 1e-12:
            return True
    return False


def leaves(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from leaves(v)
    elif isinstance(o, list):
        for v in o:
            yield from leaves(v)
    else:
        yield o


def get_path(o, path: str):
    for part in re.findall(r"[^.\[\]]+|\[\d+\]", path):
        if part.startswith("["):
            o = o[int(part[1:-1])]
        else:
            o = o[part]
    return o


def check(root: Path, rel: str, path: str, value: str) -> str:
    p = root / rel
    if not p.exists():
        return "FILE MISSING"
    parts = re.split(r"\s*-\s*(?=\d)", value) if re.match(r"^-?\d[\d.]*-\d", value) else [value]
    suf = p.suffix.lower()
    if suf == ".json":
        data = json.loads(p.read_text())
        if path:
            try:
                v = get_path(data, path)
            except (KeyError, IndexError, TypeError):
                return "PATH MISSING"
            if isinstance(v, bool):
                return "path" if str(v).lower() == value.lower() else "NOT FOUND"
            return "path" if num_match(v, value) else "NOT FOUND"
        ls = list(leaves(data))
        if all(any(num_match(x, part) for x in ls) for part in parts):
            return "leaf"
    elif suf == ".csv":
        cells = [c for row in csv.reader(p.open()) for c in row]
        nums = re.findall(r"-?\d+\.?\d*", " ".join(cells))
        if all(any(num_match(c, part) for c in cells + nums) for part in parts):
            return "leaf"
    text = p.read_text(errors="replace").replace(",", "")
    if all(part.replace(",", "") in text for part in parts):
        return "text"
    nums = re.findall(r"-?\d+\.?\d*", text)
    if all(any(num_match(n, part) for n in nums) for part in parts):
        return "text"
    return "NOT FOUND"


def main() -> None:
    root = Path(sys.argv[1])
    out = Path(sys.argv[2])
    cols = ["id", "task", "case", "quantity", "value", "unit", "label", "status", "superseded_by",
            "conflict_group", "data_file", "json_path", "sha256_data_file", "check", "report_file",
            "command", "commit", "note"]
    rows = []
    hashes: dict[str, str] = {}
    for i, (task, case, q, val, unit, label, status, sup, cg, df, jp, note) in enumerate(R, 1):
        rep, cmd, commit = TASKS[task]
        if df not in hashes:
            hashes[df] = sha256(root / df) if (root / df).exists() else "missing"
        rows.append({
            "id": f"E{i:03d}", "task": "T15" if task.startswith("T15") else ("T24 (tree)" if task == "T24tree" else ("published 8280ef0" if task == "PUB" else task)),
            "case": case, "quantity": q, "value": val, "unit": unit, "label": label, "status": status,
            "superseded_by": sup, "conflict_group": cg, "data_file": df, "json_path": jp,
            "sha256_data_file": hashes[df], "check": check(root, df, jp, val), "report_file": rep,
            "command": cmd, "commit": commit, "note": note,
        })
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    conf = out.with_name(out.stem.replace("register", "conflicts") + ".csv")
    with conf.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["conflict_group", "summary", "register_ids"])
        for k, v in CONFLICTS.items():
            ids = [r["id"] for r in rows if k in r["conflict_group"].split(",")]
            w.writerow([k, v, " ".join(ids)])
    bad = [r for r in rows if r["check"] in ("NOT FOUND", "PATH MISSING", "FILE MISSING")]
    print(f"{len(rows)} rows, {len(hashes)} data files, {len(bad)} not located")
    for r in bad:
        print("  ", r["id"], r["task"], r["quantity"], r["value"], r["data_file"], r["check"])


if __name__ == "__main__":
    main()
