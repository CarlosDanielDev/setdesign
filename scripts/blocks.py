#!/usr/bin/env python3
"""Phase 2 of setdesign: record where each section's component block comes from (`design/sections.json`).

    python3 scripts/blocks.py add --section hero --source beui.dev --version 1.4.2 \
        --file components/motion/animated-toast-stack.tsx [--install "<pinned install command>"]

A block is third-party code that is installed in the target project at a pinned version (shadcn add or
a package). It is referenced here by source, version and file, never copied into this repository.
Only component sources marked `use` in docs/SOURCES.md are accepted. Stdlib only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_sources import read_tables  # noqa: E402

SOURCES_MD = HERE.parent / "docs" / "SOURCES.md"
DEFAULT_OUT = Path("design") / "sections.json"
# Sources of the brief that ship component code (phase 2); the rest are skills or references.
COMPONENT_SOURCES = {"affectui.com", "beui.dev", "paneloui.com", "transitions.dev", "shadcn/ui"}
SEMVER = re.compile(r"\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.\-]+)?")
SHA = re.compile(r"[0-9a-f]{7,40}")


class BlockError(ValueError):
    """A block origin is incomplete or not allowed."""


def allowed_sources(sources_md=SOURCES_MD):
    """Component sources whose Use column starts with `use` in docs/SOURCES.md."""
    header, rows = read_tables(Path(sources_md).read_text(encoding="utf-8"))["sources"]
    out = set()
    for r in rows:
        name = r[0].split(" ")[0].lower()
        if name in COMPONENT_SOURCES and r[6].lower().startswith("use"):
            out.add(name)
    return out


def is_pinned(version):
    v = (version or "").strip()
    return bool(SEMVER.fullmatch(v) or SHA.fullmatch(v))


def block_problems(block, allowed=None):
    """One line per problem for a block dict; empty when the origin is complete."""
    allowed = allowed_sources() if allowed is None else allowed
    if not isinstance(block, dict):
        return ["no block of origin declared"]
    out = []
    for key in ("source", "version", "file"):
        if not str(block.get(key, "")).strip():
            out.append(f"block has no {key}")
    src = str(block.get("source", "")).strip().lower()
    if src and src not in allowed:
        out.append(f"source '{src}' is not a component source marked use in docs/SOURCES.md")
    if str(block.get("version", "")).strip() and not is_pinned(block["version"]):
        out.append(f"version '{block['version']}' is not pinned (use x.y.z or a commit sha)")
    return out


def add_section(out, name, block):
    probs = block_problems(block)
    if not str(name).strip():
        probs.append("section has no name")
    if probs:
        raise BlockError("; ".join(probs))
    out = Path(out)
    data = json.loads(out.read_text(encoding="utf-8")) if out.is_file() else {"sections": []}
    data["sections"] = [s for s in data["sections"] if s.get("name") != name] + [{"name": name, "block": block}]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return data


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("--section", required=True)
    a.add_argument("--source", required=True)
    a.add_argument("--version", required=True)
    a.add_argument("--file", required=True)
    a.add_argument("--install", default="")
    a.add_argument("--out", default=str(DEFAULT_OUT))
    args = p.parse_args(argv)
    block = {"source": args.source, "version": args.version, "file": args.file}
    if args.install:
        block["install"] = args.install
    try:
        add_section(args.out, args.section, block)
    except (BlockError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"recorded {args.section} -> {args.source}@{args.version} in {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
