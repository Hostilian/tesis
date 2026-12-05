# Programme C: super-resolution, annotated reading list

Literature-review support only, for tasks C-01 to C-09. Not results. Every DOI resolved in Crossref on 5 December 2026 with a matching title ([crossref_check.json](crossref_check.json)). Basis codes as in [A-soil-properties.md](A-soil-properties.md).

**Term used throughout.** *Super-resolution (SR)* here means producing an image on a finer grid than the sensor recorded. It can add detail that was never measured. The reading below is ordered so the thesis can say what SR can and cannot add.

## 1. The sensors (C-01, C-02)

1. **Drusch et al. (2012).** Sentinel-2: ESA's optical high-resolution mission for GMES operational services. *Remote Sensing of Environment* 120, 25–36. [doi:10.1016/j.rse.2011.11.026](https://doi.org/10.1016/j.rse.2011.11.026). Key `Drusch2012sentinel`. Basis: AB.
   The mission paper: 13 bands at 10, 20 and 60 m. The mixed resolutions are why Sentinel-2 SR exists at all (sharpening 20 m bands to 10 m).
2. **Veefkind et al. (2012).** TROPOMI on the ESA Sentinel-5 Precursor: a GMES mission for global observations of the atmospheric composition for climate, air quality and ozone layer applications. *Remote Sensing of Environment* 120, 70–83. [doi:10.1016/j.rse.2011.09.027](https://doi.org/10.1016/j.rse.2011.09.027). Key `Veefkind2012tropomi`. Basis: AB.
   TROPOMI measures atmospheric gases (NO₂, CH₄, CO, O₃ and others) at kilometre-scale pixels. It does not image the surface the way Sentinel-2 does. For C-01/C-02 this paper is the evidence that Sentinel-5P SR is an atmospheric downscaling problem, with different inputs and validation from Sentinel-2 SR. The two should not share one model or one metric.

## 2. Sentinel-2-specific SR (C-04, C-05)

3. **Brodu (2017).** Super-resolving multiresolution images with band-independent geometry of multispectral pixels. *IEEE Transactions on Geoscience and Remote Sensing* 55, 4610–4617. [doi:10.1109/TGRS.2017.2694881](https://doi.org/10.1109/TGRS.2017.2694881). Key `Brodu2017super`. Basis: AB.
   A non-deep-learning method that sharpens the 20 m and 60 m bands using geometry from the 10 m bands. A fair "classical" baseline next to bicubic interpolation in C-03.
4. **P12 — Lanaras et al. (2018).** Super-resolution of Sentinel-2 images: learning a globally applicable deep neural network (DSen2). *ISPRS Journal of Photogrammetry and Remote Sensing* 146, 305–319. [doi:10.1016/j.isprsjprs.2018.09.018](https://doi.org/10.1016/j.isprsjprs.2018.09.018). Key `Lanaras2018super`. Basis: AB.
   Trains a CNN on Sentinel-2 itself by degrading the 10 m bands, so no external high-resolution image is needed. Output stays at 10 m; it does not go finer than the best native band. Code is public on GitHub (check the licence before reuse).
5. **Salgueiro Romero, Marcello & Vilaplana (2020).** Super-resolution of Sentinel-2 imagery using generative adversarial networks. *Remote Sensing* 12, 2424. [doi:10.3390/rs12152424](https://doi.org/10.3390/rs12152424). Key `SalgueiroRomero2020super`. Basis: AB.
   Takes Sentinel-2 RGB-NIR below 10 m using a GAN trained on pairs with very-high-resolution commercial imagery (check the exact sensor in the methods). An early example of the "beyond native resolution" approach, where invented detail becomes a real risk.
6. **P14 — Aybar et al. (2024).** SEN2NAIP: a large-scale dataset for Sentinel-2 image super-resolution. *Scientific Data* 11, 1389. [doi:10.1038/s41597-024-04214-y](https://doi.org/10.1038/s41597-024-04214-y). Key `Aybar2024sen2naip`. Basis: AB.
   Paired Sentinel-2 and US NAIP aerial imagery. All pairs are in the United States, so performance on Portuguese orchards is untested (C-05).
7. **Aybar et al. (2024).** A comprehensive benchmark for optical remote sensing image super-resolution. *IEEE Geoscience and Remote Sensing Letters* 21, 1–5. [doi:10.1109/LGRS.2024.3401394](https://doi.org/10.1109/LGRS.2024.3401394). Key `Aybar2024comprehensive`. Basis: CR.
   The benchmark paper behind the open `opensr-test` package. It scores SR outputs on consistency with the low-resolution input, distance to the high-resolution reference, and hallucination. Use it as the C-07 evaluation protocol instead of inventing one.
8. **P13 — Aybar et al. (2026).** A radiometrically and spatially consistent super-resolution framework for Sentinel-2 (SEN2SR). *Remote Sensing of Environment* 334, 115222. [doi:10.1016/j.rse.2025.115222](https://doi.org/10.1016/j.rse.2025.115222). Key `Aybar2026radiometrically`. Basis: CR.
   **Metadata note:** the DOI has a 2025 stem but Crossref gives the issue year as 2026, volume 334. Cite as 2026. Code: [ESAOpenSR/SEN2SR](https://github.com/ESAOpenSR/SEN2SR) (P16; licence check pending).
9. **Sarmad, Kampffmeyer & Salberg (2025).** DiffFuSR: super-resolution of all Sentinel-2 multispectral bands using diffusion models. *IEEE Transactions on Geoscience and Remote Sensing* 63, 1–13. [doi:10.1109/TGRS.2025.3638896](https://doi.org/10.1109/TGRS.2025.3638896). Key `Sarmad2025difffusr`. Basis: AB ([arXiv:2506.11764](https://arxiv.org/abs/2506.11764)).
   Two stages: a diffusion model sharpens the RGB bands to 2.5 m, then a fusion network uses them to sharpen the other bands. The abstract reports better reflectance accuracy and less hallucination than baselines on the OpenSR benchmark (item 7). Authors' own evaluation, not independent.
10. **Mühlhaus et al. (2026).** Evaluating super-resolution models for real-world Sentinel-2 applications: a case study. *ISPRS Annals* XI-3-2026, 215–222. [doi:10.5194/isprs-annals-XI-3-2026-215-2026](https://doi.org/10.5194/isprs-annals-XI-3-2026-215-2026). Key `Muhlhaus2026evaluating`. Basis: AB.
    Compares transformer and diffusion SR on Sentinel-2 (20 → 10 m) and VENµS (10 → 5 m), then tests a downstream task (field-boundary detection). It is one of few papers that checks C-09 directly: does SR help the task, not just the picture?

## 3. General image SR methods (C-06)

11. **Dong et al. (2016).** Image super-resolution using deep convolutional networks (SRCNN). *IEEE TPAMI* 38, 295–307. [doi:10.1109/TPAMI.2015.2439281](https://doi.org/10.1109/TPAMI.2015.2439281). Key `Dong2016image`. Basis: AB.
12. **Lim et al. (2017).** Enhanced deep residual networks for single image super-resolution (EDSR). *CVPR Workshops*, 1132–1140. [doi:10.1109/CVPRW.2017.151](https://doi.org/10.1109/CVPRW.2017.151). Key `Lim2017enhanced`. Basis: AB.
13. **Ledig et al. (2017).** Photo-realistic single image super-resolution using a generative adversarial network (SRGAN). *CVPR*, 105–114. [doi:10.1109/CVPR.2017.19](https://doi.org/10.1109/CVPR.2017.19). Key `Ledig2017photo`. Basis: AB.
14. **Wang et al. (2019).** ESRGAN: enhanced super-resolution generative adversarial networks. *ECCV 2018 Workshops*, LNCS, 63–79. [doi:10.1007/978-3-030-11021-5_5](https://doi.org/10.1007/978-3-030-11021-5_5). Key `Wang2019esrgan`. Basis: AB.
15. **Liang et al. (2021).** SwinIR: image restoration using Swin Transformer. *ICCV Workshops*, 1833–1844. [doi:10.1109/ICCVW54120.2021.00210](https://doi.org/10.1109/ICCVW54120.2021.00210). Key `Liang2021swinir`. Basis: AB.
16. **Saharia et al. (2022 early access; 2023 issue).** Image super-resolution via iterative refinement (SR3). *IEEE TPAMI*. [doi:10.1109/TPAMI.2022.3204461](https://doi.org/10.1109/TPAMI.2022.3204461). Key `Saharia2022image`. Basis: AB.
    **Metadata note:** Crossref still holds the early-access record (2022, pages 1–14). Check the final volume and pages on the publisher page before formal citation.
    Items 11–16 trace the main families in order: CNN (SRCNN, EDSR), GAN (SRGAN, ESRGAN), transformer (SwinIR) and diffusion (SR3). All were built for photographs. GANs and diffusion models are designed to produce plausible texture, which is the property that makes them risky for measurement.

## 4. Measuring fidelity and the risk of invented detail (C-07, C-08)

17. **Wang et al. (2004).** Image quality assessment: from error visibility to structural similarity (SSIM). *IEEE Transactions on Image Processing* 13, 600–612. [doi:10.1109/TIP.2003.819861](https://doi.org/10.1109/TIP.2003.819861). Key `Wang2004image`. Basis: AB.
18. **Zhang et al. (2018).** The unreasonable effectiveness of deep features as a perceptual metric (LPIPS). *CVPR*, 586–595. [doi:10.1109/CVPR.2018.00068](https://doi.org/10.1109/CVPR.2018.00068). Key `Zhang2018unreasonable`. Basis: AB.
19. **Blau & Michaeli (2018).** The perception–distortion tradeoff. *CVPR*, 6228–6237. [doi:10.1109/CVPR.2018.00652](https://doi.org/10.1109/CVPR.2018.00652). Key `Blau2018perception`. Basis: AB.
    Proves that an SR method cannot be both best at matching the true pixels and best at looking realistic. For a thesis about measurement, this is the formal reason to prefer pixel-fidelity metrics (RMSE per band, spectral angle) over perceptual ones (LPIPS), and to report both.

## Gaps found in this pass

- No peer-reviewed SR study on Portuguese or Mediterranean orchards was found.
- No study was found that validates Sentinel-2 SR output against independent Portuguese aerial imagery (C-08). The national orthophoto series from DGT is the candidate reference; its licence and dates need checking.
- No study was found on super-resolving Sentinel-5P/TROPOMI data for agriculture; C-01 may end as "out of scope, with reasons".
