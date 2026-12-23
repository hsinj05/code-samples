# Code Samples — Technical Program Analyst (DEM)

Portfolio samples shared as a follow-up for the Concora Credit Decision Engine Management interview. These are visualization and data-structure artifacts rather than underwriting or production rule-engine code.

## Contents

- `python/linked_brushing_app.py` — PyQt6 + `pandas` linked scatter/bubble viewer with CLI column/numeric validation, comma-stripping `to_numeric` coercion, and `NaN`-safe scaling.
- `python/radial_viewer.py` — Interactive matplotlib radial tree viewer with recursive JSON schema validation, CLI flags, fold/unfold state, and collision-aware label placement.
- `python/sample_tree.json` — Minimal example hierarchy for `radial_viewer.py`.
- `d3/trade_network.js` — D3 trade-flow map with deterministic force-based positioning, link/threshold filtering, and zoom counter-scaling.

## Engineering Notes & Tradeoffs

- **Linked brushing app:** Hovering currently triggers a full chart redraw (`update_both_charts`), which rebuilds colorbars and selectors; in production I would mutate scatter/annotation artists in place and externalize CSV column mappings.
- **Radial viewer:** `arrange_labels` can trigger an extra `draw_idle()` pass on layout changes, and `annotation.arrow_patch` should be guarded if styling changes.
- **Trade network:** Kept as a browser-side reference; client-side state and DOM queries are coupled inside `draw()`.
