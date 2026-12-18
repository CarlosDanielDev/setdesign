---
name: blocks-fit
description: Phase 2 of setdesign. Use after the visual direction is approved, to build each interface section from a real, tested component block, installed at a pinned version, and to record its source, version and file in design/sections.json.
---

# blocks-fit: build from real blocks, not from a blank page

Writing complex components from scratch is where an agent slips most. This skill assembles each section
from a component block that already exists, and records where it came from. The agent integrates and
adjusts; it does not invent.

## Preconditions

- Phase 1 is done: `python3 scripts/dna_check.py` passes (the owner approved `design/dna.json`).

## Allowed sources

Only the component sources marked `use` in `docs/SOURCES.md`: shadcn/ui, beui.dev (public MIT library),
affectui.com (free MIT items), paneloui.com (free MIT items) and transitions.dev (free recipes). Never a
source marked `exclude` or `reference-only`. Never the Pro items of a source.

## Steps

1. List the sections of the screen (hero, pricing, table, and so on).
2. For each section, pick one block from an allowed source whose look fits `design/dna.json`.
3. Install it in the target project at a pinned version: the source's own install command (shadcn CLI
   or package) with an explicit version, never `latest`.
4. Adapt spacing, radius, type and motion to the measures of `design/dna.json`.
5. Record the origin:
   `python3 scripts/blocks.py add --section <name> --source <source> --version <x.y.z or sha> --file <path in the target project>`.
6. Run the gate `python3 scripts/block_origin.py`. A section with no declared block fails it.

## Rules

- Third-party code is referenced by source, version and file. It is never copied into the setdesign
  repository (`git ls-files | grep -c vendor` must print 0).
- A section with no suitable block is reported to the owner; do not write it from scratch silently.

## Out of scope

The visual choice (phase 1) and the ban list (phase 3).
