# Satellite intelligence — design reference

## Product and audience
Academic earth-observation workspace for students and research reviewers. The primary task is to inspect public observations, understand uncertainty and trace evidence. V7 is the homepage; satellite imagery is the default.

## Implemented visual system
Source of truth: docs/research-ui.css and docs/v7.css. Use system sans-serif; use monospace only where technical values need it. Background #111a20, panel #18252b, text #e7eeed, muted #b4c3c6, border #34454c, active accent #78dfca, focus #f1ce7b. Preserve the semantic roles; never recolor scientific layers for decoration. Prefer quiet surfaces, consistent 8px radii, 12–32px spacing, tabular numerical values, readable captions and compact headings. Do not copy brand assets or create a marketing landing page over the explorer.

## Interaction
Preserve map controls, observed/demo separation, legend, extent, units, acquisition date, model selection, attribution and empty states. Keyboard focus, reduced motion, labels, contrast, responsive width and explicit status are release gates. Use purposeful brief feedback, not decorative animation. Keep previous versions accessible.

## Reference workflow
Taste and the existing design stack establish direction. Awesome DESIGN.md (https://github.com/VoltAgent/awesome-design-md, pinned 7bbe41f49bf73c902d5825b4374976c3be3f3f62) is a local reference library; Linear analysis informs restraint, hierarchy and contrast, not brand identity. Individual reference files may carry separate terms; do not redistribute their contents. Compare against Copernicus Browser and the actual public map workflow. Use approved references only; no screenshot copying of trademarks or proprietary assets.
Apply the original local reference-to-code skill, Vercel Web Interface Guidelines and Playwright CLI, then the existing scientific release tests. See DESIGN-V7.md and TODO.md. This document describes the existing system plus review requirements, not proof of completed accessibility or visual certification.
