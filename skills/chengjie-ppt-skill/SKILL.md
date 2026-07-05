---
name: chengjie-ppt-skill
description: Convert image2.0/imagegen-generated slide screenshots, image-only PPT pages, and polished report PNGs into object-level editable PowerPoint decks. Use when the user asks to turn generated PPT images into editable .pptx, preserve layout/style, split text/shapes/icons, avoid full-slide screenshots, run image-to-editable-ppt plus Presentations QA, or create a reusable editable replica workflow.
---

# Chengjie PPT Skill

## Overview

Use this skill to turn one or more generated slide images into a PowerPoint deck whose text, cards, lines, arrows, shapes, and icons are independently editable. This skill is a routing and QA layer on top of `$image-to-editable-ppt` and `Presentations`; it exists because imagegen-style PPT screenshots often look polished but need strict object separation and repeated PowerPoint-oriented visual checks.

## Required Skill Stack

Before converting, load and follow these skills in order:

1. `$image-to-editable-ppt` for `editppt prepare`, page reconstruction, page manifests, page validation, record, and finalize.
2. `Presentations` for final PPTX rendering, overflow checks, and visual QA with `render_slides.py` and `slides_test.py`.
3. Optional: `imagegen-scene-ppt` audit scripts when available, especially `audit_pptx_editability.py` and `compare_render.py`.

If any required skill is missing, state the missing skill and continue only with an equivalent local fallback. Never degrade to a full-slide screenshot.

## Core Contract

- Do not insert the original full slide image as a whole-page background or whole-page picture.
- Use independent PowerPoint text boxes for every semantic text block.
- Use native PowerPoint shapes for cards, borders, dividers, circles, dashed lines, connectors, arrows, axes, chart bars, and labels.
- Use separate image objects only for visual glyphs or illustrations whose internals do not need to be editable.
- Keep image glyphs separate from text; do not leave duplicate labels inside bitmap assets.
- Build connectors and arrows before placing nodes, glyphs, and text so lines stay behind content.
- Preserve slide aspect ratio, palette, typography hierarchy, spacing, header/footer, decorative elements, and references.
- After every manual manifest or page edit, regenerate the page PPTX/preview and re-run final deck validation.

## Workflow

### 1. Prepare Inputs

Create a dedicated run directory and run:

```bash
editppt prepare <slide-image-1> <slide-image-2> ... \
  --job-dir <absolute-run-dir> \
  --max-concurrent-pages <n>
```

Prefer the source image dimensions as the authoritative coordinate system. Record each source image's pixel size and final slide size. If the source is near 16:9 but not exactly 1600x900, always convert coordinates through the manifest source size instead of hardcoding preview pixels.

### 2. Inject The Reconstruction Prompt

Read `references/prompt-template.md` when generating page-worker prompts. Append the full user constraints to every page worker prompt, including:

- no full-slide screenshot fallback;
- object-level text, shapes, lines, arrows, icons, and containers;
- image/text separation;
- no cropped or distorted glyphs;
- export-preview, inspect, fix, and re-export requirements.

For multi-page work, dispatch one page worker per page through the normal `$image-to-editable-ppt` flow. For single-page work, use local page-reconstructor mode only after `editppt run dispatch --local`.

### 3. Rebuild Each Page

For each page:

1. Decide background strategy. Prefer native white/solid background plus native shapes. Do not use the source slide as a page background.
2. Build structural shapes first: page bands, cards, panels, dividers, circles, dashed lines, connectors, arrows.
3. Separate visual assets with `editppt image edit` or deterministic transparent asset extraction. Each unrelated icon or illustration must become its own movable image object.
4. Place text last as editable text boxes. Use manual line breaks where the source has intentional line wrapping.
5. Generate `manifest.json`, `imagegen-jobs.json`, `page.pptx`, `preview.png`, `split_assets_contact.png`, `validation.json`, and `page_result.json`.
6. Run `editppt page validate` or `editppt run record` validation before accepting the page.

### 4. Finalize Carefully

Before `editppt run finalize`, check `deck_manifest.json`:

- `job_dir` must point to the active run directory, not an older copied run.
- every page entry must point to the current `pages/page_NNN/manifest.json`.
- if you cloned or polished a previous run, update `job_dir` before finalizing.

This check matters: if `job_dir` points to an old run, the page-level `page.pptx` can look fixed while the final deck still uses old object coordinates.

Finalize with:

```bash
editppt run finalize <absolute-run-dir>
```

Copy the final deck to the requested output path only after validation passes.

### 5. QA The Final PPTX

Use the final deck, not only the page-level PPTX, for QA:

```bash
python <Presentations>/container_tools/render_slides.py <final.pptx>
python <Presentations>/container_tools/slides_test.py <final.pptx>
python <this-skill>/scripts/audit_editable_pptx.py <final.pptx> --json <audit.json>
```

If `imagegen-scene-ppt` is available:

```bash
python <imagegen-scene-ppt>/scripts/audit_pptx_editability.py <final.pptx> --json <audit.json>
python <imagegen-scene-ppt>/scripts/compare_render.py \
  --reference <source-1.png> --reference <source-2.png> \
  --render <rendered-slide-1.png> --render <rendered-slide-2.png> \
  --out-dir <compare-dir>
```

Inspect final rendered previews or a contact sheet. Fix unintended:

- icon drift or glyph-centering errors;
- text wrapping differences;
- text overlap or clipping;
- image cropping or distortion;
- line/arrow layer issues;
- near-full-slide picture objects.

For alignment complaints, inspect the final `.pptx` XML or use the audit script to verify actual final object boxes. Do not rely only on `page.pptx`; PowerPoint opens the final deck.

## Common Fix Patterns

- **Final deck ignores page fixes**: check `deck_manifest.job_dir`; update it to the active run and re-finalize.
- **Icons look shifted in PowerPoint**: verify the bitmap transparent boundary and final object box. Rebuild the icon as a transparent foreground asset with a bounding box that matches the source glyph, then re-finalize and inspect final XML.
- **Text wraps differently**: widen the text box, add intentional line breaks, or lower only the affected font size. Re-render and inspect.
- **Cards or circles drift**: derive positions from source pixels and convert through `source.width_px/source.height_px`, not preview dimensions.
- **QA passes but user screenshot still looks off**: compare the user's screenshot area against the original source crop and final rendered crop. Fix the actual final deck, then produce a new final render.

## Delivery

Final response must include:

- final `.pptx` path;
- validation status;
- text box count, native shape count, and independent image object count;
- explicit statement that no full-slide screenshot was used;
- any known residual visual limitation, if present.

Use `references/prompt-template.md` for the user-facing prompt to run this workflow again.
