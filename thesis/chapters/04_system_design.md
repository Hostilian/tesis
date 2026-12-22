# Chapter 4: System Design

The method in Chapter 3 is simple. The harder part is making every number traceable. Anyone should be able to start from a figure in Chapter 5, find the exact images it came from, run one command and get the same figure. This chapter describes how the software does that.

## Pipeline stages

The case study runs as one command per case:

```
python pipeline/run_case_study.py run pipeline/case_studies/alqueva_olive.json
python pipeline/run_case_study.py run pipeline/case_studies/neves_corvo_mine.json
```

Each run goes through the same stages:

1. **Read the case file.** A small JSON file names the study-area window, the index, the four Sentinel-2 images (by STAC item ID), the threshold grid and the case-specific steps.
2. **Fetch.** The pipeline asks the Earth Search STAC API for each item, then reads only the study-area window from the cloud-optimised GeoTIFFs over HTTPS. Nothing else is downloaded.
3. **Compute.** It applies the scale and offset, masks invalid pixels, computes the index difference, sets the threshold from the control pair, flags change and keeps patches of 1 ha or more (Chapter 3).
4. **Compare.** A separate command, `evaluate-cos`, queries the DGT OGC API for COS 2018 and COS 2025 polygons in the same window and computes the agreement and the block bootstrap.
5. **Write.** The outputs are a run record (manifest), result tables in JSON and CSV, figures, web-map overlays and the change patches as GeoJSON.

Two helper commands document the image choice: `discover` lists every candidate scene for a window and date range, and `screen` makes a coarse map of a whole tile to show why the study-area window was chosen.

## Data access

Every input is reached through an open standard:

| Data | Standard | Service |
|---|---|---|
| Sentinel-2 L2A | STAC API, cloud-optimised GeoTIFF | Earth Search (Element 84); Microsoft Planetary Computer for the provider check |
| COS land-use map | OGC API Features | Direção-Geral do Território |
| Change patches and COS clips | GeoJSON | written by the pipeline |

STAC lets the pipeline name each image by a stable ID instead of a file path [R250]. Cloud-optimised GeoTIFFs let it read one window of a 110 km tile without downloading the whole tile. No account, API key or token is needed for any of these services.

Two services failed during the work, and the pipeline had to deal with both. The DGT API returned HTTP 503 for a short time on 26 November 2026, so `evaluate-cos` stops with an error instead of silently skipping the comparison. The DGT API also refuses any page that starts at feature 1,000 or later, so plain paging cannot return more than 1,000 polygons for one query. The pipeline pages by the table's numeric key instead, and stops with an error if it cannot show that it read every polygon in the window.

## The run record

Every run writes a manifest. It holds:

- the run ID and the start and end time;
- the exact command and the SHA-256 hash of the case file;
- the code commit and the Python environment;
- the STAC catalogue, the item IDs and the image links that were read;
- the processing choices (threshold rule, masks, patch size);
- the SHA-256 hash of every output file.

The latest runs were `alqueva_olive-20261220T172120Z` (27.0 s) and `neves_corvo_mine-20261220T172200Z` (15.3 s), not counting the image reads. Offline tests check that every public output file still matches the hash in its manifest. If someone edits a result by hand, the tests fail. Outputs are only ever regenerated with the command.

## Independent re-implementation

A pipeline can be consistent with itself and still be wrong. To check this, a second program (`verify_independent.py`) shares no code with the pipeline. It reads the STAC items and the image windows on its own and recomputes the joint valid pixels, the threshold and the increase and decrease areas. For both cases every checked number matched the pipeline's run (`all_match = true`). The register of extended checks also records a pinned container that reproduces the main numbers offline.

## Second sources

The same structure makes it cheap to add a second source. Each second source is one more module that reads the same window and writes its own JSON file:

- Microsoft Planetary Computer for the same Sentinel-2 images (interoperability);
- Landsat for an independent optical sensor;
- Sentinel-1 radar, which sees through clouds and responds to structure rather than colour;
- ESA WorldCover for a land-cover label under each flag;
- a terrain model.

Adding a source took one reader function and one summary, because the window, the grid and the manifest format were already fixed. The hard part was not the code. It was deciding what a disagreement between two sources means (Chapter 6).

## Web delivery

The results are published as static web pages on GitHub Pages under `docs/case-study/`. The pages show the before and after images, the change layer and the tables. The page loads its data from the same JSON files that the manifest hashes. A short usability test of the page is recorded in the repository. Because the site is static, it needs no server and costs nothing to host.

## What is kept out

Full-resolution GeoTIFFs are written locally and are not stored in Git, because they are large and can be rebuilt with the command. Private data, such as farm boundaries, are not used in the case study and are not in the repository.
