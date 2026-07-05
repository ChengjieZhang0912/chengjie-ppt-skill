# chengjie-ppt-skill

Chengjie PPT Skill is a Codex skill for converting image2.0/imagegen-generated PPT screenshots or polished slide PNGs into object-level editable PowerPoint decks.

It routes Codex through:

- `image-to-editable-ppt` for decomposition, page manifests, validation, record, and finalization
- `Presentations` for render checks, overflow checks, and final PPTX QA
- a bundled audit script for editable object counts and full-slide image detection

## Install

```bash
python ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo ChengjieZhang0912/chengjie-ppt-skill \
  --path skills/chengjie-ppt-skill
```

Restart Codex after installation so `$chengjie-ppt-skill` is loaded.

## Use

```text
Use $chengjie-ppt-skill to convert these generated slide images into an object-level editable PPTX: {IMAGE_PATHS}. Output to {OUTPUT_PATH}. Follow the no-full-slide-screenshot rule, split all text/shapes/icons, run final render QA, and report object counts.
```

The full reusable prompt is in `skills/chengjie-ppt-skill/references/prompt-template.md`.
