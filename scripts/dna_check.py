#!/usr/bin/env python3
"""Gate `dna-check`: no JSX or CSS before the owner approves the visual direction.

    python3 scripts/dna_check.py [--root PROJECT] [--dna PATH]    # exit 0 pass, 1 fail

Fails when `design/dna.json` lacks any required measure (font, type_scale, spacing, radius, contrast,
transition_ms) or when `approved_by` is empty. With no dna file it fails only if the project already
holds UI source files (.jsx, .tsx, .css). Stdlib only.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dna import REQUIRED, _filled  # noqa: E402

UI_SUFFIXES = {".jsx", ".tsx", ".css"}
SKIP_DIRS = {".git", "node_modules", "tests", "docs", "design"}


def problems(dna):
    out = [f"missing or empty measure: {k}" for k in REQUIRED if not _filled(dna.get(k))]
    approved = dna.get("approved_by")
    if not isinstance(approved, str) or not approved.strip():
        out.append("approved_by is empty: the owner must approve the visual direction")
    return out


def ui_files(root):
    return [p for p in root.rglob("*")
            if p.suffix.lower() in UI_SUFFIXES and p.is_file()
            and not (set(p.relative_to(root).parts[:-1]) & SKIP_DIRS)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".")
    ap.add_argument("--dna", default=None)
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    path = Path(args.dna) if args.dna else root / "design" / "dna.json"
    if not path.is_file():
        found = ui_files(root)
        if found:
            print(f"{path}: missing, but UI files exist (e.g. {found[0].relative_to(root)})", file=sys.stderr)
            return 1
        print("dna-check: no design/dna.json and no UI files yet; nothing to approve")
        return 0
    try:
        dna = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        print(f"{path}: not valid JSON ({exc})", file=sys.stderr)
        return 1
    found = problems(dna)
    for line in found:
        print(f"dna-check: {line}", file=sys.stderr)
    if found:
        return 1
    print(f"dna-check: ok, approved by {dna['approved_by']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
