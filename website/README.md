# website

A static site built with Vite and TypeScript. It shows two plates of 1,000 tiles, one per evaluation image, for AugReg-B/16 and SAM-B/16 under the clean, gradient and random conditions, plus 14 saved cases and an export of a case record.

From this folder:

```
npm ci
npm run build     # runs build/project_data.py, then vite build into dist/
npm run check     # build/check_projection.py compares every projected field with the run outputs
npm run preview   # serves dist/ on 127.0.0.1
```

- `SITE_BASE`: the path the host serves the site under. Unset, the build uses relative paths (`./`).
- `build/project_data.py` writes `public/data.json` from claims.json and the validated run outputs. It stops if a validation did not pass, an input hash changed or a shown figure is not a claims.json display value. Class words come from `build/imagenet-class-words.json` (timm v1.0.31 synset and lemma lists, both sha256 recorded).
- `tools/check_export.py <export.json>`, run from the package root, checks an exported case record against `dist/data.json`.
- QA ran with the toolkit's checks (39 of 39 passed, `qa/qa-report.json`); the design notes are `UI-SPEC.md` and `UNSLOP_REVIEW.md`.
