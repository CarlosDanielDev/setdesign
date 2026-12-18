#!/usr/bin/env python3
"""Gate `block-origin`: every section declares the block it was built from.

    python3 scripts/block_origin.py [--root PROJECT] [--sections PATH]    # exit 0 pass, 1 fail

Fails when `design/sections.json` has no sections, or a section lacks a name, or a block with source,
pinned version and file. With no sections file it fails only if the project already holds UI source
files (.jsx, .tsx, .css). Stdlib only.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blocks import allowed_sources, block_problems  # noqa: E402

UI_SUFFIXES = {".jsx", ".tsx", ".css"}
SKIP_DIRS = {".git", "node_modules", "tests", "docs", "design"}


def problems(doc, allowed=None):
    allowed = allowed_sources() if allowed is None else allowed
    sections = doc.get("sections") if isinstance(doc, dict) else None
    if not isinstance(sections, list) or not sections:
        return ["no sections declared"]
    out = []
    for i, s in enumerate(sections):
        name = str(s.get("name", "")).strip() if isinstance(s, dict) else ""
        label = name or f"#{i + 1}"
        if not name:
            out.append(f"section {label} has no name")
        for p in block_problems(s.get("block") if isinstance(s, dict) else None, allowed):
            out.append(f"section {label}: {p}")
    return out


def ui_files(root):
    return [p for p in root.rglob("*")
            if p.suffix.lower() in UI_SUFFIXES and p.is_file()
            and not (set(p.relative_to(root).parts[:-1]) & SKIP_DIRS)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".")
    ap.add_argument("--sections", default=None)
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    path = Path(args.sections) if args.sections else root / "design" / "sections.json"
    if not path.is_file():
        found = ui_files(root)
        if found:
            print(f"{path}: missing, but UI files exist (e.g. {found[0].relative_to(root)})", file=sys.stderr)
            return 1
        print("block-origin: no design/sections.json and no UI files yet; nothing to check")
        return 0
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        print(f"{path}: not valid JSON ({exc})", file=sys.stderr)
        return 1
    found = problems(doc)
    for line in found:
        print(f"block-origin: {line}", file=sys.stderr)
    if found:
        return 1
    print(f"block-origin: ok, {len(doc['sections'])} section(s) with a declared block")
    return 0


if __name__ == "__main__":
    sys.exit(main())
