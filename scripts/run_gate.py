#!/usr/bin/env python3
"""Run every command of the `gate` list in .wave.json, in order; stop at the first failure.

    python3 scripts/run_gate.py [--wave PATH]    # exit 0 all green, 1 first failing command's code or 1

CI and a local run use the same entry point, so the gate cannot drift from the workflow.
Stdlib only.
"""
import argparse
import json
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--wave", default=str(ROOT / ".wave.json"))
    a = p.parse_args(argv)
    wave = Path(a.wave)
    gate = json.loads(wave.read_text(encoding="utf-8")).get("gate")
    if not isinstance(gate, list) or not gate:
        print(f"{wave}: `gate` must be a non-empty list", file=sys.stderr)
        return 2
    for cmd in gate:
        print(f"$ {cmd}", flush=True)
        code = subprocess.run(shlex.split(cmd), cwd=wave.resolve().parent).returncode
        if code != 0:
            print(f"gate FAILED: `{cmd}` exited {code}", file=sys.stderr)
            return code or 1
    print("gate: all commands passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
