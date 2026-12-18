#!/usr/bin/env python3
"""Check the ban list and the finishing skills of phase 3.

    python3 scripts/check_banlist.py    # exit 0 ok, 1 with one line per problem

- rules/banlist.md lists exactly the nine patterns, each with a description, and each has a detector in slop_check.py.
- The skill `slop-guard` reads rules/banlist.md.
- Every skill on its `Loads:` line is marked `use` in docs/SOURCES.md (approved by the audit of issue #2).

Stdlib only.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_sources import read_tables  # noqa: E402
from slop_check import DETECTORS  # noqa: E402

ROOT = HERE.parent
ITEM = re.compile(r"^- `([a-z0-9-]+)`:\s*(.*\S)\s*$")


def parse_banlist(text):
    out = {}
    for line in text.splitlines():
        m = ITEM.match(line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def loaded_skills(skill_text):
    m = re.search(r"^Loads:\s*(.+)$", skill_text, re.M)
    return [s.strip() for s in m.group(1).split(",") if s.strip()] if m else []


def approved_skills(sources_md=ROOT / "docs" / "SOURCES.md"):
    _header, rows = read_tables(Path(sources_md).read_text(encoding="utf-8"))["sources"]
    return {r[0].split(" ")[0].lower() for r in rows if r[6].lower().startswith("use")}


def unapproved(skill_text):
    ok = approved_skills()
    return [s for s in loaded_skills(skill_text) if s.lower() not in ok]


def problems():
    out = []
    ban = ROOT / "rules" / "banlist.md"
    skill = ROOT / "skills" / "slop-guard" / "SKILL.md"
    if not ban.is_file():
        return [f"{ban.relative_to(ROOT)}: missing"]
    items = parse_banlist(ban.read_text(encoding="utf-8"))
    for ident in sorted(set(DETECTORS) - set(items)):
        out.append(f"rules/banlist.md: missing item `{ident}`")
    for ident in sorted(set(items) - set(DETECTORS)):
        out.append(f"rules/banlist.md: item `{ident}` has no detector in slop_check.py")
    if len(items) != 9:
        out.append(f"rules/banlist.md: expected 9 items, found {len(items)}")
    if not skill.is_file():
        return out + ["skills/slop-guard/SKILL.md: missing"]
    text = skill.read_text(encoding="utf-8")
    if "rules/banlist.md" not in text:
        out.append("skills/slop-guard/SKILL.md: does not read rules/banlist.md")
    if not loaded_skills(text):
        out.append("skills/slop-guard/SKILL.md: no `Loads:` line")
    for name in unapproved(text):
        out.append(f"skills/slop-guard/SKILL.md: loads `{name}`, which docs/SOURCES.md does not mark `use`")
    return out


def main():
    found = problems()
    for line in found:
        print(line, file=sys.stderr)
    if found:
        return 1
    print("banlist: 9 items, detectors present, finishing skills approved")
    return 0


if __name__ == "__main__":
    sys.exit(main())
