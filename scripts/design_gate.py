#!/usr/bin/env python3
"""Design gate entry point that setwave calls (contract: docs/GATE-CONTRACT.md).

    python3 scripts/design_gate.py --issue N [--labels a,b] [--diff FILE] [--target DIR] [--plugin DIR]

Prints ONE line of JSON on stdout. Exit 0 = pass or skipped, exit 1 = anything else.
Runs only when the issue has the `interface` label; a diff that touches UI files
without the label adds a warning and never blocks. Stdlib only, no network.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
SCHEMA = 1
TRIGGER_LABEL = "interface"
UI_EXTENSIONS = (".tsx", ".jsx", ".vue", ".svelte", ".css", ".scss", ".html")
# What the three checks can read (slop_check.py SUFFIXES, dna_check.py and block_origin.py UI_SUFFIXES); the
# gate refuses to call an `interface` issue green when it finds none of these (#24).
READABLE_EXTENSIONS = (".jsx", ".tsx", ".css", ".html", ".vue", ".svelte")
SKIP_DIRS = {".git", "node_modules", "tests", "docs", "rules", "design", "dist", "build"}
STACKS = {".swift": "Swift (iOS/macOS)", ".kt": "Kotlin (Android)", ".java": "Java (Android)", ".dart": "Flutter (Dart)",
          ".m": "Objective-C", ".cs": "C# (.NET)", ".rs": "Rust", ".go": "Go", ".py": "Python", ".rb": "Ruby",
          ".ts": "TypeScript (no .tsx)", ".js": "JavaScript (no .jsx)"}
CHECKS = (("dna", "dna_check.py"), ("blocks", "block_origin.py"), ("slop", "slop_check.py"))
EVIDENCE_LIMIT = 4000


def result(status, **extra):
    base = {"schema": SCHEMA, "status": status, "issue": None, "triggered": False, "trigger": "none",
            "checks": [], "ui_files": [], "warnings": []}
    base.update(extra)
    return base


def ui_files(names):
    return [n for n in names if n.lower().endswith(UI_EXTENSIONS)]


def detect_stack(target):
    """(readable web files, names of the other stacks found) under `target`, skipping dependency and build dirs."""
    readable, others = 0, set()
    for p in Path(target).rglob("*"):
        if not p.is_file() or set(p.relative_to(target).parts[:-1]) & SKIP_DIRS:
            continue
        ext = p.suffix.lower()
        if ext in READABLE_EXTENSIONS:
            readable += 1
        elif ext in STACKS:
            others.add(STACKS[ext])
    return readable, sorted(others)


def run_check(name, script, plugin, target):
    p = subprocess.run([sys.executable, "-I", str(plugin / "scripts" / script), "--root", str(target)],
                       capture_output=True, text=True)
    text = (p.stdout + p.stderr).strip()
    return {"name": name, "script": f"scripts/{script}", "exit": p.returncode, "evidence": text[-EVIDENCE_LIMIT:]}


def evaluate(args):
    labels = [x.strip().lower() for x in (args.labels or "").split(",") if x.strip()]
    names = []
    if args.diff:
        names = [ln.strip() for ln in Path(args.diff).read_text(encoding="utf-8").splitlines() if ln.strip()]
    ui = ui_files(names)
    out = result("skipped", issue=args.issue, ui_files=ui)
    if TRIGGER_LABEL not in labels:
        if ui:
            out["warnings"].append(f"diff touches UI files but the issue has no `{TRIGGER_LABEL}` label; gate not run")
        return out
    out.update(triggered=True, trigger="label")
    plugin = Path(args.plugin)
    if not (plugin / ".claude-plugin" / "plugin.json").is_file():
        out.update(status="plugin_missing", error=f"{plugin}: .claude-plugin/plugin.json not found; install setdesign")
        return out
    readable, others = detect_stack(args.target)
    if not readable:
        found = ", ".join(others) if others else "no source files it can read"
        out.update(status="unsupported_stack", error=(
            f"unsupported stack: found {found}; the gate v1 reads only web files ({', '.join(READABLE_EXTENSIONS)}), "
            "so the design was NOT checked. Follow the manual mode (Shared/Regras/Design-Primeiro.md, section "
            "'Fora da web') and record the review by hand"))
        return out
    out["checks"] = [run_check(n, s, plugin, Path(args.target)) for n, s in CHECKS]
    out["status"] = "pass" if all(c["exit"] == 0 for c in out["checks"]) else "fail"
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--issue", type=int)
    ap.add_argument("--labels", default="")
    ap.add_argument("--diff", default=None, help="file with one changed path per line")
    ap.add_argument("--target", default=".", help="repo under work (default: cwd)")
    ap.add_argument("--plugin", default=str(PLUGIN_ROOT), help="setdesign install dir")
    try:
        args = ap.parse_args(argv)
        if args.issue is None:
            raise ValueError("--issue is required")
        out = evaluate(args)
    except (SystemExit, ValueError, OSError) as e:
        msg = str(e) if not isinstance(e, SystemExit) else "invalid arguments"
        out = result("error", error=msg)
    print(json.dumps(out, separators=(",", ":")))
    return 0 if out["status"] in ("pass", "skipped") else 1


if __name__ == "__main__":
    sys.exit(main())
