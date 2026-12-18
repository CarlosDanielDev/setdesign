#!/usr/bin/env python3
"""Validate docs/SOURCES.md (the third-party source audit, issue #2).

Modes:
  (no flag)   the Sources table is complete and consistent with brief rule 5
  --excluded  every excluded source is listed with a reason, and only those
  --local     locally installed skills exist and match the recorded version

Python standard library only. No network unless --check-links is given.
Exit code 0 = pass, 1 = check failed, 2 = usage or parse error.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOC = ROOT / "docs" / "SOURCES.md"

# Sources the issue requires in the table (matched as a lowercase prefix).
REQUIRED = [
    "inspora.design", "uizze.com", "aiforui.dev", "aiforui.dev/polish",
    "affectui.com", "beautifului.dev", "beui.dev", "rareui.com",
    "paneloui.com", "transitions.dev", "shadcn/ui",
    "extract-taste", "taste-skill", "impeccable",
    "make-interfaces-feel-better", "web-interface-guidelines",
    "revenue-centric-design", "skills by @emilkowalski",
]
LOCAL_REQUIRED = [
    "impeccable", "make-interfaces-feel-better", "taste",
    "ui-ux-pro-max", "frontend-design",
]
SOURCE_COLUMNS = [
    "source", "exists", "license", "agent consumption",
    "offline", "risk", "use", "proof",
]
LOCAL_COLUMNS = ["skill", "file", "version", "license", "note"]
USE_VALUES = ("use", "reference-only", "exclude")

# Where to read a version when the recorded file is not itself the version file.
EXTRA_VERSION_PROBES = {
    "ui-ux-pro-max": ["plugins/marketplaces/ui-ux-pro-max-skill/.claude-plugin/plugin.json"],
    "impeccable": ["plugins/marketplaces/impeccable/.claude-plugin/plugin.json"],
}


def fail(errors, msg):
    errors.append(msg)


def read_tables(text):
    """Return {section title: (header cells, [row cells])} for pipe tables."""
    tables = {}
    section = None
    rows = []
    for line in text.splitlines() + ["## END"]:
        if line.startswith("## "):
            if section and rows:
                header, body = rows[0], rows[2:]  # rows[1] is the separator
                tables[section] = (header, body)
            section, rows = line[3:].strip().lower(), []
        elif section and line.startswith("|"):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return tables


def load(doc):
    try:
        text = Path(doc).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read {doc}: {exc}", file=sys.stderr)
        sys.exit(2)
    return read_tables(text)


def table(tables, name, columns):
    if name not in tables:
        print(f"error: section '## {name.title()}' not found", file=sys.stderr)
        sys.exit(2)
    header, rows = tables[name]
    if [h.lower() for h in header] != columns:
        print(f"error: '{name}' header must be {columns}, got {header}", file=sys.stderr)
        sys.exit(2)
    for r in rows:
        if len(r) != len(columns):
            print(f"error: row with {len(r)} cells in '{name}': {r[:1]}", file=sys.stderr)
            sys.exit(2)
    return rows


def not_verified(cell):
    return cell.lower().startswith("not verified")


def check_sources(rows, errors):
    names = [r[0].lower() for r in rows]
    for req in REQUIRED:
        if not any(n == req or n.startswith(req + " ") for n in names):
            fail(errors, f"missing required source: {req}")
    for r in rows:
        name, exists, lic, cons, offline, risk, use, proof = r
        for col, cell in zip(SOURCE_COLUMNS, r):
            if not cell:
                fail(errors, f"{name}: empty cell '{col}'")
        if not use.lower().startswith(USE_VALUES):
            fail(errors, f"{name}: 'use' must start with one of {USE_VALUES}, got '{use}'")
        if "http" not in proof:
            fail(errors, f"{name}: proof column needs at least one URL")
        unverified = not_verified(exists) or not_verified(lic) or not_verified(cons)
        if unverified and not use.lower().startswith("exclude"):
            fail(errors, f"{name}: license, existence or consumption is not verified, so use must be exclude (brief rule 5)")
        if use.lower().startswith("use") and "mit" not in lic.lower() and "apache" not in lic.lower() and "custom" not in lic.lower():
            fail(errors, f"{name}: 'use' without a recognised license in the license column")


def excluded_names(rows):
    return {r[0].lower() for r in rows if r[6].lower().startswith("exclude")}


def check_excluded(src_rows, ex_rows, errors):
    listed = {}
    for r in ex_rows:
        if len(r) != 2:
            fail(errors, f"excluded row must have 2 cells: {r}")
            continue
        if not r[1]:
            fail(errors, f"{r[0]}: excluded without a reason")
        listed[r[0].lower()] = r[1]
    wanted = excluded_names(src_rows)
    for name in sorted(wanted - set(listed)):
        fail(errors, f"{name}: marked exclude in Sources but missing from Excluded")
    for name in sorted(set(listed) - wanted):
        fail(errors, f"{name}: in Excluded but not marked exclude in Sources")
    return listed


def read_version(path):
    """Version from SKILL.md front matter or a JSON manifest; None if absent."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    if path.suffix == ".json":
        try:
            return str(json.loads(text).get("version") or "") or None
        except ValueError:
            return None
    front = re.match(r"---\n(.*?)\n---", text, re.S)
    if front:
        m = re.search(r"^\s*version:\s*['\"]?([^'\"\n]+)", front.group(1), re.M)
        if m:
            return m.group(1).strip()
    return None


def check_local(rows, claude_dir, strict, errors):
    names = [r[0].lower() for r in rows]
    for req in LOCAL_REQUIRED:
        if req not in names:
            fail(errors, f"missing local skill row: {req}")
    for name, rel, version, _lic, _note in rows:
        path = claude_dir / rel
        if not path.is_file():
            print(f"ABSENT   {name}: {path} (skipped; use --strict to fail)")
            if strict:
                fail(errors, f"{name}: file not found: {path}")
            continue
        recorded = re.match(r"[0-9][^ ]*", version)
        if not recorded:
            print(f"OK       {name}: file present, no version recorded ({rel})")
            continue
        probes = [path] + [claude_dir / p for p in EXTRA_VERSION_PROBES.get(name.lower(), [])]
        found = [v for v in (read_version(p) for p in probes) if v]
        if recorded.group(0) in found:
            print(f"OK       {name}: version {recorded.group(0)} ({rel})")
        else:
            print(f"MISMATCH {name}: recorded {recorded.group(0)}, found {found or 'none'}")
            fail(errors, f"{name}: recorded version {recorded.group(0)} not found (found {found or 'none'})")


def check_links(rows):
    """Optional. A bot checkpoint (HTTP 429) is reported, never bypassed."""
    for r in rows:
        for url in re.findall(r"https?://[^\s;)]+", r[7]):
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "check-sources/1"})
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    print(f"{resp.status} {url}")
            except urllib.error.HTTPError as exc:
                print(f"{exc.code} {url}")
            except (urllib.error.URLError, OSError) as exc:
                print(f"ERR {url} ({exc})")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--doc", default=str(DEFAULT_DOC), help="path to SOURCES.md")
    p.add_argument("--excluded", action="store_true", help="check the excluded list")
    p.add_argument("--local", action="store_true", help="check locally installed skills")
    p.add_argument("--claude-dir", default=str(Path.home() / ".claude"), help="Claude config dir for --local")
    p.add_argument("--strict", action="store_true", help="with --local, fail when a skill file is absent")
    p.add_argument("--check-links", action="store_true", help="optional: HEAD each proof URL (needs network)")
    args = p.parse_args(argv)

    tables = load(args.doc)
    errors = []
    src_rows = table(tables, "sources", SOURCE_COLUMNS)

    if args.local:
        check_local(table(tables, "local skills", LOCAL_COLUMNS), Path(args.claude_dir), args.strict, errors)
    elif args.excluded:
        ex_rows = tables.get("excluded", (None, []))[1]
        listed = check_excluded(src_rows, ex_rows, errors)
        for name, reason in listed.items():
            print(f"EXCLUDED {name}: {reason}")
    else:
        check_sources(src_rows, errors)
        print(f"{len(src_rows)} sources checked")
        if args.check_links:
            check_links(src_rows)

    for e in errors:
        print(f"FAIL {e}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
