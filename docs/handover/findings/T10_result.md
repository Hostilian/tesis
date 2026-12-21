# T10_result

- **Status:** done
- **Commit:** 8280ef033b0c95391578a110bb89f0f680596de6
- **Commands:** `python pipeline/run_case_study.py run pipeline/case_studies/alentejo_box2.json`, then `python pipeline/run_case_study.py evaluate-cos pipeline/case_studies/alentejo_box2.json`
- **Python:** 3.13.18. **Run time:** 13.5 s pipeline, 20 s COS evaluation, about 45 min box selection.
- **Box (chosen by a rule written before the run):** -8.384, 37.907 to -8.270, 37.997. COS2018 permanent-crop share 0.1961 [COS-derived].
- **Scenes:** S2A_29SNC_20180818_1_L2A (before), S2C_29SNC_20250821_0_L2A (after), the same as Alqueva.
- **Key numbers [observation-derived result]:** threshold 0.15 (control_p99; Alqueva 0.30), increase 1,696.80 ha, decrease 928.17 ha, control flagged share 0.81 %.
- **COS agreement, new permanent crop vs NDVI increase [observation-derived result]:** pixel F1 0.684 (P 0.744, R 0.633); polygon F1 0.727 over 386 units. Alqueva [public observation]: pixel 0.570, polygon 0.387.
- **Failures:** the first selection run failed on the DGT server's offset ≥ 1000 limit (HTTP 429); worked around by splitting the query box. Libraries were installed unpinned. Full details in T10_second_box.md section 7.
- **Files:** T10_second_box.md, T10_selection_rule.md, T10_data/
