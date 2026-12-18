# Ban list: generic AI looks

Project rules for interface work. The skill `slop-guard` reads this file; the gate
`python3 scripts/slop_check.py` finds these patterns in the source and fails with `file:line`.
The idea of the list is credited to @hewarsaber in `docs/BRIEF.md`.

To keep one finding on purpose, put `slop-ok: <id>` in a comment on the same or the previous line, and say why.

- `purple-gradient`: purple, violet or fuchsia gradient, in CSS (`linear-gradient` with a purple hex) or Tailwind (`from-purple-*`, `via-violet-*`).
- `three-feature-cards`: a row of 3 feature cards (a 3-column grid followed by three card or feature blocks).
- `tiny-uppercase-eyebrow`: tiny uppercase text above every title (`uppercase` with `text-xs` or a font size of 12px or less).
- `pulsing-icon`: a pulsing icon (`animate-pulse` on an icon, or a pulse animation on an icon selector).
- `glowing-text`: glowing text (`text-shadow` with zero offsets and a blur of 6px or more).
- `emoji-lucide-spam`: emoji spam (4 or more emoji in one file) and Lucide icon spam (6 or more icons imported from `lucide-react` in one file).
- `fake-dashboard-hero`: a fake dashboard picture inside a hero section.
- `wall-of-text`: a paragraph of more than 600 characters.
- `fictional-names`: worn-out fictional names such as Sarah Chen or Marcus Chen (the checker also knows John Doe, Jane Doe, Emily Chen and Alex Johnson).
