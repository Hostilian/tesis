<!-- Front matter for thesis/compile_pdf.py; LaTeX copy in thesis/latex/front_matter.tex. Keep both in step. -->

# Thesis Assignment

[Insert the signed assignment sheet (zadání) exported from UIS here.]

# Declaration

[Paste the declaration text from the current CZU PEF thesis template, then sign.]

**Use of AI tools.** I used Claude (Anthropic) to help with translation, reference checks, the literature review and drafting the text of chapters 1 and 3 to 7 from my own result files, with my supervisor's approval. Every number in the text is traced to a result file in the repository, and I take responsibility for the whole text.

In Prague on ____________________          Signature: ____________________

# Acknowledgement

[Optional acknowledgement, written by the author.]

# Abstract

**Space-Based Economic Intelligence: Detecting Hidden Resource Anomalies Using Open Satellite APIs**

This thesis tests whether free satellite data and open APIs can map surface change in a way that anyone can trace and repeat. I compared Sentinel-2 images from August 2018 and August 2025 in two areas of the Alentejo, Portugal: the Alqueva irrigation area, where orchards expanded, and the Neves-Corvo mine. The threshold was set by a fixed rule from a pair of images 20 days apart, and the results were checked against the Portuguese land-use map COS. At Alqueva the method found about 2,260 ha of vegetation increase (block-bootstrap interval 1,817 to 2,708 ha). Where it flagged an increase, COS mostly agreed that the land became permanent crop (precision 0.81), but it found fewer than half of the new permanent crop (recall 0.44). The area changed strongly with the threshold and the image dates. At Neves-Corvo the change appeared only after a median correction, and the method did not transfer to a second mine. A model trained on the yearly series did much better in the same region, but less well outside it. Every number traces to a run record with the image IDs, the code version and output hashes, and an independent re-implementation reproduced the key numbers. Free data show where the land changed and how uncertain the area is. They do not show what the land became or why.

**Keywords:** Sentinel-2; change detection; NDVI; Alentejo; reproducibility; open data; land use

# Abstrakt

**[Název práce česky, as in UIS]**

[Abstrakt]

**Klíčová slova:** [klíčová slova]
