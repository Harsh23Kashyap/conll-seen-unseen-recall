# website

Static site (Vite and TypeScript). Every headline number is read from claims.json display_values; per-document counts come from results/run-1/per_document.json through build/project_data.py.

- `npm ci`, then `npm run build` (writes dist/), `npm run check` (compares dist/data.json back to claims.json and results/), `npm run preview` (127.0.0.1 only).
- Base path: set `SITE_BASE` before building; the default is `./`.
- tools/check_export.py checks a downloaded case record against the bundled data.json.
- UI-SPEC.md and UNSLOP_REVIEW.md record the design and its review.
