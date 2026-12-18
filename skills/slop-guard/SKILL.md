---
name: slop-guard
description: Phase 3 of setdesign. Use while building and before finishing interface code, to apply the project ban list in rules/banlist.md, run the slop-check gate, and load the finishing skills (impeccable, make-interfaces-feel-better, web-interface-guidelines) that the source audit approved.
---

# slop-guard: cut generic AI looks at the root

Even with good components, an agent decorates too much if nothing stops the classic habits. This skill
puts a direct ban list in the project and a gate that can fail.

Loads: impeccable, make-interfaces-feel-better, web-interface-guidelines

## Steps

1. Read `rules/banlist.md`. Its nine patterns are forbidden in the code you write.
2. Load the finishing skills on the `Loads:` line by name, installed the way each one documents. They are
   the ones marked `use` in `docs/SOURCES.md`; never copy their text or code into this repository.
   - impeccable: steering commands and deterministic rules against generic AI visuals.
   - make-interfaces-feel-better: concentric radius, optical alignment, tabular numbers.
   - web-interface-guidelines: keyboard navigation, visible focus, click areas.
3. Before you call the work done, run `python3 scripts/slop_check.py`. It prints `file:line: id: message`
   for each finding. Fix the code, or add `slop-ok: <id>` with a reason when the finding is a false positive.
4. `python3 scripts/check_banlist.py` proves the list and the loaded skills are intact.

## Not loaded

Skills that `docs/SOURCES.md` marks `reference-only` or `exclude` are not loaded here. The audit marks
revenue-centric-design `reference-only` because of its custom license; read it, never vendor it.

## Out of scope

Checking the rendered page in a browser (phase 4).
