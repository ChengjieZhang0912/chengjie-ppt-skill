# Final QA Checklist

Use this checklist after generating the final `.pptx`.

## Structural QA

- Final PPTX opens as a valid PowerPoint package.
- Slide count matches the input image count.
- `deck_manifest.json` has `job_dir` pointing at the active run directory.
- No image object covers 90% or more of both slide width and slide height.
- Text boxes, native shapes, and picture objects are all present.
- Every semantic text block is editable text, not baked into a bitmap.
- Cards, borders, dividers, circles, connectors, arrows, and chart primitives are native shapes.
- Independent icons or illustrations are separate picture objects.

## Visual QA

- Render the final deck, not only page-level PPTX files.
- Compare the final render against the original image at full-slide level.
- Crop and compare any area the user flags, especially footers, icon rows, charts, and dense text groups.
- Check icon centering inside circles or containers.
- Check text wrapping and line breaks against the source.
- Check layering: lines/arrows behind nodes, labels, and icons.
- Check that transparent bitmap boundaries do not cause visual drift in PowerPoint.

## Fix Loop

1. Fix the relevant page manifest or asset.
2. Regenerate the page PPTX and page preview.
3. Re-run page validation.
4. Ensure `deck_manifest.job_dir` points to the current run.
5. Re-finalize.
6. Render the final deck again.
7. Re-run object audit and overflow checks.

Do not call the work complete until the final deck, not an intermediate page deck, passes QA.
