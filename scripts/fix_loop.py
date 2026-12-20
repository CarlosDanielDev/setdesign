#!/usr/bin/env python3
"""Round ledger for the fix-until-clean skill (skills/fix-until-clean/SKILL.md).

    python3 scripts/fix_loop.py start  [--author NAME] [--state FILE]
    python3 scripts/fix_loop.py review --reviewer NAME --findings FILE|- [--state FILE]
    python3 scripts/fix_loop.py reproduced ID --check CMD --exit N [--state FILE]
    python3 scripts/fix_loop.py fixed ID [--state FILE]
    python3 scripts/fix_loop.py status [--state FILE]

One loop is a list of rounds in FILE (default design/fix-loop.json). Each round is one
independent review. A round is a review plus the fixes of its blockers; the next review
is the next round. At most 3 rounds. The script refuses anything that breaks the loop:

- a review by the author of the change (not independent), or a second review in a round
  whose blockers are not all reproduced and fixed;
- marking a blocker reproduced when its check passed (--exit 0): no failing check, no fix;
- marking a blocker fixed before it was reproduced;
- a 4th round, or any change after the loop ended.

Exit codes: 0 the command was recorded (or, for status, the loop is clean); 1 refused, or
for status the loop is not clean (open or unresolved); 2 bad input. The setwave gate
(scripts/design_gate.py) does not read the ledger, so docs/GATE-CONTRACT.md is unchanged.
Stdlib only.
"""
import argparse
import json
import sys
from pathlib import Path

MAX_ROUNDS = 3
DEFAULT_STATE = Path("design") / "fix-loop.json"
SCHEMA = 1


class Refused(Exception):
    """The command would break the loop rules."""


def load(path):
    try:
        state = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"{path}: no loop yet; run `fix_loop.py start` first")
    except ValueError as e:
        raise ValueError(f"{path}: not valid JSON ({e})")
    if not isinstance(state, dict) or state.get("schema") != SCHEMA or not isinstance(state.get("rounds"), list):
        raise ValueError(f"{path}: not a fix-loop ledger (schema {SCHEMA})")
    return state


def save(path, state):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def verdict(state):
    """clean, unresolved or open, from the rounds recorded so far."""
    rounds = state["rounds"]
    if not rounds:
        return "open"
    last = rounds[-1]
    if not last["blockers"]:
        return "clean"
    if len(rounds) >= MAX_ROUNDS:
        return "unresolved"
    return "open"


def current(state):
    if not state["rounds"]:
        raise Refused("no review recorded yet; run `fix_loop.py review` first")
    if verdict(state) != "open":
        raise Refused(f"the loop ended: {verdict(state)}")
    return state["rounds"][-1]


def find(rnd, bid):
    for b in rnd["blockers"]:
        if b["id"] == bid:
            return b
    raise Refused(f"round {rnd['round']} has no blocker `{bid}`")


def read_findings(src):
    text = sys.stdin.read() if src == "-" else Path(src).read_text(encoding="utf-8")
    try:
        data = json.loads(text)
    except ValueError as e:
        raise ValueError(f"findings are not valid JSON ({e})")
    if isinstance(data, dict):
        data = data.get("blockers")
    if not isinstance(data, list):
        raise ValueError('findings must be a JSON list of {"id", "summary"} (or {"blockers": [...]})')
    out, seen = [], set()
    for i, f in enumerate(data):
        if not isinstance(f, dict) or not str(f.get("id", "")).strip() or not str(f.get("summary", "")).strip():
            raise ValueError(f'finding {i + 1} needs a non-empty "id" and "summary"')
        bid = str(f["id"]).strip()
        if bid in seen:
            raise ValueError(f"finding id `{bid}` appears twice")
        seen.add(bid)
        out.append({"id": bid, "summary": str(f["summary"]).strip(), "reproduced": None, "fixed": False})
    return out


def cmd_start(a):
    path = Path(a.state)
    if path.exists():
        raise Refused(f"{path} already exists; finish or remove that loop before starting another")
    save(path, {"schema": SCHEMA, "max_rounds": MAX_ROUNDS, "author": a.author or "", "rounds": []})
    return f"fix-loop: started, at most {MAX_ROUNDS} rounds"


def cmd_review(a):
    state = load(a.state)
    reviewer = a.reviewer.strip()
    if not reviewer:
        raise ValueError("--reviewer must name who reviewed")
    if state["author"] and reviewer.lower() == state["author"].strip().lower():
        raise Refused(f"`{reviewer}` wrote the change; the review must come from an independent reviewer")
    v = verdict(state)
    if v != "open":
        raise Refused(f"the loop ended: {v}")
    if state["rounds"]:
        pending = [b["id"] for b in state["rounds"][-1]["blockers"] if not b["fixed"]]
        if pending:
            raise Refused(f"round {len(state['rounds'])} still has blockers not fixed: {', '.join(pending)}")
    blockers = read_findings(a.findings)
    n = len(state["rounds"]) + 1
    state["rounds"].append({"round": n, "reviewer": reviewer, "blockers": blockers})
    save(a.state, state)
    v = verdict(state)
    return f"fix-loop: round {n}/{MAX_ROUNDS} reviewed by {reviewer}, {len(blockers)} blocker(s); {v}"


def cmd_reproduced(a):
    state = load(a.state)
    rnd = current(state)
    b = find(rnd, a.id)
    if b["fixed"]:
        raise Refused(f"`{a.id}` is already fixed")
    if a.exit == 0:
        raise Refused(f"`{a.check}` exited 0, so `{a.id}` is not reproduced; do not fix what no check shows")
    b["reproduced"] = {"check": a.check, "exit": a.exit}
    save(a.state, state)
    return f"fix-loop: `{a.id}` reproduced by `{a.check}` (exit {a.exit})"


def cmd_fixed(a):
    state = load(a.state)
    rnd = current(state)
    b = find(rnd, a.id)
    if not b["reproduced"]:
        raise Refused(f"`{a.id}` has no failing check yet; reproduce it before the fix")
    b["fixed"] = True
    save(a.state, state)
    left = [x["id"] for x in rnd["blockers"] if not x["fixed"]]
    tail = f"still open: {', '.join(left)}" if left else f"all fixed; run review for round {rnd['round'] + 1}"
    return f"fix-loop: `{a.id}` fixed; {tail}"


def report(state):
    rounds = state["rounds"]
    v = verdict(state)
    lines = [f"fix-loop: {v} after {len(rounds)}/{MAX_ROUNDS} round(s)"]
    for r in rounds:
        ids = ", ".join(b["id"] for b in r["blockers"]) or "none"
        lines.append(f"  round {r['round']}: reviewer {r['reviewer']}, blockers: {ids}")
    if rounds and v != "clean":
        last = rounds[-1]
        lines.append("unresolved blockers:" if v == "unresolved" else "blockers of the last round:")
        for b in last["blockers"]:
            repro = b["reproduced"]
            how = f"reproduced by `{repro['check']}` (exit {repro['exit']})" if repro else "not reproduced"
            fixed = ", fixed, waiting for the next review" if b["fixed"] else ""
            lines.append(f"  - {b['id']}: {b['summary']} ({how}{fixed})")
    if v == "unresolved":
        lines.append("NOT done: blockers remain after the last round. Report them to the owner.")
    elif v == "open":
        lines.append("NOT done: the loop is still open.")
    return "\n".join(lines)


def cmd_status(a):
    state = load(a.state)
    return report(state), verdict(state) == "clean"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("start", "review", "reproduced", "fixed", "status"):
        p = sub.add_parser(name)
        p.add_argument("--state", default=str(DEFAULT_STATE))
        if name == "start":
            p.add_argument("--author", default="", help="who wrote the change; that name cannot review it")
        elif name == "review":
            p.add_argument("--reviewer", required=True)
            p.add_argument("--findings", required=True, help='JSON list of {"id","summary"}; [] when clean; - for stdin')
        elif name in ("reproduced", "fixed"):
            p.add_argument("id")
            if name == "reproduced":
                p.add_argument("--check", required=True, help="the command that shows the blocker")
                p.add_argument("--exit", type=int, required=True, help="its exit code")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "status":
            text, clean = cmd_status(a)
            print(text)
            return 0 if clean else 1
        print({"start": cmd_start, "review": cmd_review, "reproduced": cmd_reproduced, "fixed": cmd_fixed}[a.cmd](a))
        return 0
    except Refused as e:
        print(f"fix-loop: refused: {e}", file=sys.stderr)
        return 1
    except (ValueError, OSError) as e:
        print(f"fix-loop: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
