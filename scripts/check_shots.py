#!/usr/bin/env python3
"""Check that a PR shows a screenshot of every state, each one named after its state.

    python3 scripts/check_shots.py <PR> [--repo OWNER/NAME]    # reads the PR body and comments with gh
    python3 scripts/check_shots.py --json pr.json              # offline: {"body": "...", "comments": [{"body": "..."}]}

A state counts when the text holds a Markdown image whose alt text is the state name, for example
`![populated](https://.../populated.png)`. The state names are in scripts/browser/states.json.
Exit 0 all present, 1 with the missing states. Stdlib only (the `gh` CLI only without --json).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

STATES_FILE = Path(__file__).resolve().parent / "browser" / "states.json"
IMAGE = re.compile(r"!\[([^\]]+)\]\((https?://[^)\s]+)\)")


def required_states():
    return json.loads(STATES_FILE.read_text(encoding="utf-8"))["states"]


def pr_text(data):
    parts = [data.get("body") or ""]
    parts += [c.get("body") or "" for c in data.get("comments") or []]
    return "\n".join(parts)


def missing_states(text, states):
    named = {m.group(1).strip() for m in IMAGE.finditer(text)}
    return [s for s in states if s not in named]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pr", nargs="?")
    ap.add_argument("--repo")
    ap.add_argument("--json")
    args = ap.parse_args(argv)
    if args.json:
        data = json.loads(Path(args.json).read_text(encoding="utf-8"))
    elif args.pr:
        cmd = ["gh", "pr", "view", args.pr, "--json", "body,comments"] + (["--repo", args.repo] if args.repo else [])
        done = subprocess.run(cmd, capture_output=True, text=True)
        if done.returncode != 0:
            print(done.stderr.strip() or "gh failed", file=sys.stderr)
            return 2
        data = json.loads(done.stdout)
    else:
        ap.error("give a PR number or --json")
    missing = missing_states(pr_text(data), required_states())
    for s in missing:
        print(f"check_shots: no screenshot named '{s}'", file=sys.stderr)
    if missing:
        return 1
    print(f"check_shots: all {len(required_states())} states have a named screenshot")
    return 0


if __name__ == "__main__":
    sys.exit(main())
