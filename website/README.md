# Website

Static site for this study: the question and verdict, the paper's method, the reproduction, the extension, and a cell inspector with an exportable case card.

- `npm ci && npm run build` writes `dist/` (index.html, 404.html, data.json). `build/project_data.py` builds data.json only from validated results.
- `npm run check` compares every projected claim and cell back to claims.json and results/primary/.
- `python3 website/tools/check_export.py <case-card.json>` (from the package folder) checks an exported case card against dist/data.json.
- Design: UI-SPEC.md, palette.json, design-entry.json. Review: UNSLOP_REVIEW.md.
