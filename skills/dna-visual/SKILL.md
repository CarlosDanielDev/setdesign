---
name: dna-visual
description: Phase 1 of setdesign. Use before any JSX or CSS on interface work, to take a visual reference apart into real measures (font, type scale, spacing, radius, contrast, transition time) and record them in design/dna.json for the owner to approve.
---

# dna-visual: take the visual DNA before writing code

Asking for a style by adjective ("minimal", "premium") leaves the model too much room to guess. This skill
replaces the adjective with measures read from a real reference. No JSX and no CSS until the owner approves.

## Sources for the reference

Use only sources marked `use` in `docs/SOURCES.md`.

- Reference the owner supplies: a URL of their own product, a CSS file, or a screenshot. This is the main
  path, because the catalog sites of the brief (inspora.design, uizze.com) are excluded in `docs/SOURCES.md`.
- Optional measuring helper: the extract-taste skill (`ibelick/skills`, MIT) for a rendered page or image.
  Reference it by name; never copy its code here.

## Steps

1. Get one reference from the owner. Do not pick a catalog site yourself.
2. Measure it.
   - CSS file, HTML file or URL with inline styles: `python3 scripts/dna.py measure <ref> --out design/dna.json`.
   - Rendered page or image: measure with extract-taste or by eye, write a JSON file with the six
     measures below, then `python3 scripts/dna.py write --reference <name> --measures <file> --out design/dna.json`.
3. Check the file lists every measure; if `measure` or `write` reports one missing, take it, do not invent it.
4. Show the owner `design/dna.json` and the reference side by side. Stop and wait.
5. Only the owner approves: `python3 scripts/dna.py approve --by "<owner name>"`. Never fill
   `approved_by` yourself, and never write JSX or CSS before it is filled.
6. The gate `python3 scripts/dna_check.py` must pass before the first JSX or CSS file.

## The six measures

| Key | Meaning |
|---|---|
| `font` | font families in use |
| `type_scale` | font sizes in px, ascending |
| `spacing` | margin, padding and gap values in px |
| `radius` | border radius values in px |
| `contrast` | colour pairs with their WCAG ratio and the lowest ratio |
| `transition_ms` | transition durations in milliseconds |

## Out of scope

Components (phase 2) and the ban list (phase 3).
