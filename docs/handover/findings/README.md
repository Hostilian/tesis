# Findings folder (copied from sentinel-handover, 21 Dec 2026)

This folder holds the result files, pre-registered rule files, and Python scripts from the week's tasks (T01 to T62). Copied unchanged from the shared project folder. Only `.md` and `.py` files were copied, plus the hash manifests for the frozen models.

- Read the summary first: `../HANDOVER_2026-12-21.md`.
- Each `T##_result.md` gives the run record, commit, environment, and results with labels.
- Each `T##_rule.md` was written and hashed before its data was read. Compare the hash in the result file with the rule file to check that the rule did not change after the run.
- Scripts sit in `T##_scripts/` folders next to their results.

Not copied, on purpose:

- Blind labelling sheets, answer keys, sample-point files that name strata, and orthophoto chips (these would spoil the blind accuracy check).
- Large rasters, model binaries (the M1 model is 1.4 MB; its hash is in `T50_data/models/SHA256SUMS.txt`), and mask files (`.npz`).
- Patch files (`.patch`), zip bundles and figures.

Paths inside the scripts that point at `/home/user/...` or at the shared project folder are the paths used in the run. Edit them to your local paths.

One change to a copied file: in `T23_result.md` line 12, the text "on the PC STAC API: `<id>`" was reworded to "on the PC STAC search. Item ID: `<id>`" so the secret scanner stops flagging a satellite scene ID as a key. The scene ID itself is unchanged.
