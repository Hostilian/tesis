# Programme C: full-text reading notes

Literature-review support only. Method of reading as in [E-fulltext-notes.md](E-fulltext-notes.md); spot-check numbers against the PDF before citing.

---

## C1. Mühlhaus et al. (2026), SR models on real Sentinel-2 tasks

*Evaluating super-resolution models for real-world Sentinel-2 applications: a case study.* ISPRS Annals XI-3-2026, 215–222. [doi:10.5194/isprs-annals-XI-3-2026-215-2026](https://doi.org/10.5194/isprs-annals-XI-3-2026-215-2026). Key `Muhlhaus2026evaluating`. Open access.

- Data: Sentinel-2 10 m RGB-NIR patches from 10 European tiles, degraded 2× by bicubic downsampling for training; 10 non-European tiles for validation. VENµS 5 m from SEN2VENµS (§3.1).
- Models: SwinIR, MAT, PFT (transformers) and EDiffSR (diffusion); L1 loss only (§3.2–3.3).
- Reference metrics on Sentinel-2 validation (Table 2), PSNR / SSIM: transformers about 38.0 / 0.942; EDiffSR 34.1 / 0.883.
- No-reference on real 20 → 10 m (Table 3), FID: bicubic 34.1; transformers about 21.5; EDiffSR 17.2. **The diffusion model wins on FID (looks realistic) but loses on PSNR/SSIM (less faithful).** This is the perception–distortion trade-off (`Blau2018perception`) in practice.
- Downstream task (Table 5): field-boundary F1 at 1-pixel tolerance on two tiles. Bicubic 0.830 / 0.752; transformers about 0.841 / 0.778; EDiffSR 0.793 / 0.704. **Transformers gain about 1–3 points over bicubic; the diffusion model is worse than bicubic.**
- Authors' limits: bicubic degradation is unrealistic; one downstream task; the parcel selection uses the bicubic mask, which may favour the baseline (§5).
- Code/data availability: not stated.

## C2. Aybar et al. (2024), OpenSR-test benchmark

*A comprehensive benchmark for optical remote sensing image super-resolution.* IEEE GRSL 21, art. 5003105. [doi:10.1109/LGRS.2024.3401394](https://doi.org/10.1109/LGRS.2024.3401394). Key `Aybar2024comprehensive`. Read from the University of Valencia repository copy.

- Pairs: Sentinel-2 L2A 10 m with **same-day** NAIP (2.5 m), SPOT (2.5 m) or VENµS (5 m). Cloudy pairs removed (§II).
- Quality control: co-registration with LightGlue/DISK, pairs shifted > 30 m dropped; per-band histogram matching; spectral angle threshold; manual inspection.
- Three groups of metrics: consistency with the low-resolution input (reflectance, spectral angle, spatial shift); synthesis (high-frequency detail added); correctness, split into **omission, improvement and hallucination** scores.
- Only RGB bands are evaluated.
- Findings: generative models (SR4RS, a diffusion model) hallucinate more; a CNN trained on photos (SuperImage) omits more. The diffusion model moved pixels by more than 1 pixel at 10 m.
- Limits: small datasets; single-image SR only; hallucination thresholds set by three experts.
- Availability: [opensr-test](https://esaopensr.github.io/opensr-test/) framework; datasets on Hugging Face (`isp-uv-es/opensr-test`). Paper CC BY-NC-ND 4.0; software licence to check in the repository.

## C3. Sarmad, Kampffmeyer & Salberg (2025), DiffFuSR

*DiffFuSR: super-resolution of all Sentinel-2 multispectral bands using diffusion models.* IEEE TGRS 63. [doi:10.1109/TGRS.2025.3638896](https://doi.org/10.1109/TGRS.2025.3638896). Key `Sarmad2025difffusr`. Read from [arXiv:2506.11764v2](https://arxiv.org/abs/2506.11764).

- Stage 1: a diffusion model sharpens Sentinel-2 RGB to 2.5 m. Trained on harmonised NAIP and WorldStrat imagery, with blind blur and noise degradation and a contrastive degradation encoder (§III-A).
- Stage 2: three small fusion networks (about 202k parameters each, MTF-GLP based) sharpen the 10, 20 and 60 m band groups using the super-resolved RGB. Trained self-supervised on Sentinel-2 alone with the Wald protocol (§III-B).
- Code: [github.com/NorskRegnesentral/DiffFuSR](https://github.com/NorskRegnesentral/DiffFuSR). Licence not yet checked.
- **Not read:** the results tables and limitations section (the reader could not reach them). Do not cite numbers from this paper until the PDF is read.

## C4. SEN2SR (Aybar et al., 2026) and SEN2NAIP (Aybar et al., 2024)

Open full text not yet located for SEN2SR. SEN2NAIP is open access in *Scientific Data*; not read in this pass. Both stay at basis `AB`.

---

## What programme C can take from these papers

| Question | Answer so far | Source |
|---|---|---|
| Does SR help a real Sentinel-2 task? | Small gain (1–3 F1 points) for transformers on field boundaries; diffusion made it worse. One task, one region. | C1 Table 5 |
| How should invented detail be measured? | Omission / improvement / hallucination scores against same-day high-resolution references. | C2 |
| Is there an open evaluation tool? | Yes: `opensr-test`. | C2 |
| Are there Portuguese reference pairs? | None found. | — |

## C-G6. Super-resolution judged by downstream tasks (added 6 Dec 2026)

| Paper | Basis | What it does | Relevance to G6 |
|---|---|---|---|
| Ziaja et al. (2026; issue 2027), *Expert Systems with Applications* 135000, [doi:10.1016/j.eswa.2026.135000](https://doi.org/10.1016/j.eswa.2026.135000) | FT (web page) | Trains Sentinel-2 super-resolution with road and building segmentation built into the loss, for both multi-image and single-image models. Evaluated on the MuS2 benchmark with WorldView-2 references. Reports that task-driven training also helps two tasks it was not trained on: agricultural field boundary delineation and land cover (Dice against OSM masks). The gain is clearest when the inputs are real Sentinel-2 images rather than simulated ones. Code: github.com/kplabs-pl/task-driven-sr (licence not checked). | The closest published test of whether super-resolved Sentinel-2 helps a farm-relevant task. It covers field boundaries, not orchards or leaf traits. Pairs with Mühlhaus et al. (2026, C notes) on downstream field boundaries. |
| Cai et al. (2026), *European Journal of Remote Sensing*, [doi:10.1080/22797254.2026.2767342](https://doi.org/10.1080/22797254.2026.2767342) | AB (publisher metadata) | Proposes three evaluation metrics (RNFI, RNSI, ISPS) that tie super-resolution quality to building and land-cover segmentation in urban scenes. | Supports the point that image-similarity scores alone do not show downstream usefulness. Urban, not agricultural. |
| Salgueiro et al. (2021), *Remote Sensing* 13, 5007; Zabalza et al. (2022), *Remote Sensing* 14, 2890 | CR | Iberian groups super-resolving the 20 m and 60 m Sentinel-2 bands to 10 m (residual dense networks; spectral attention). | Band sharpening (20 m → 10 m) is the step a red-edge leaf-N workflow would use. Neither paper tests orchards. |
| Chanev et al. (2025), *Remote Sensing* 17, 957 | CR | Tests a commercial super-resolved Sentinel-2 product ("Deep Resolution 3.0") for winter crop identification and barley yield prediction. | A downstream agricultural test of a super-resolution product, outside Iberia. |
