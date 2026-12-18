# Gate contract: what setwave sends and receives

setwave calls one command. setdesign owns the checks; setwave only has the hook (ADR 0001, option A,
hook built in setwave#179). There is no new public command: the owner keeps saying "use setwave".

```
python3 scripts/design_gate.py --issue <N> [--labels a,b] [--diff FILE] [--target DIR] [--plugin DIR]
```

## Input

| Flag | Meaning |
|---|---|
| `--issue N` | Issue number. Required. |
| `--labels a,b` | Labels of the issue, comma separated, case-insensitive. |
| `--diff FILE` | Text file, one changed path per line (`git diff --name-only`). Optional. |
| `--target DIR` | Repo under work; the checks read it. Default: current directory. |
| `--plugin DIR` | Where setdesign is installed. Default: the directory of the script. |

## Trigger

Option A of the ADR stub, with B as a warning only.

- Label `interface` on the issue: the gate runs. The owner controls it.
- No label and the diff touches UI files: the gate does **not** run. It adds a warning and exits 0.
  UI files are the extensions `.tsx`, `.jsx`, `.vue`, `.svelte`, `.css`, `.scss`, `.html`.
- No label and no UI files: nothing runs, no warning. The handoff for such an issue stays as it was.

## Output

One line of JSON on stdout, schema 1:

| Field | Value |
|---|---|
| `schema` | `1` |
| `status` | `pass`, `fail`, `skipped`, `plugin_missing`, `unsupported_stack`, `polish_not_run` or `error` |
| `issue` | The issue number received. |
| `triggered` | `true` when the label started the run. |
| `trigger` | `label` or `none`. |
| `checks` | List of `{name, script, exit, evidence}`. Names: `dna`, `blocks`, `slop`, `polish`. `evidence` is the last 4000 characters of the check output, with `file:line` for slop findings. Empty when not triggered. |
| `ui_files` | UI files found in the diff. |
| `warnings` | Strings. Never block. |
| `error` | Only for `plugin_missing`, `unsupported_stack`, `polish_not_run` and `error`: the reason. |

## Exit codes

| Code | When |
|---|---|
| 0 | `pass` (every check exit 0) or `skipped` (not triggered). |
| 1 | `fail` (a check failed), `plugin_missing`, `unsupported_stack`, `polish_not_run`, or `error` (bad arguments, or an unreadable `design/polish.json`). |

No other code is used, so setwave treats 0 as green and anything else as red.

## Plugin missing

If the label is set and `.claude-plugin/plugin.json` is not under `--plugin`, the gate exits 1 with
status `plugin_missing`: the issue stops at the gate with a clear message, never silently skips design.
If setwave cannot even start the script (setdesign not installed at all), the shell returns 127 or 2 and
no JSON: setwave must read that as red too. An issue without the label ignores a missing plugin.

## Unsupported stack

An empty green is not a pass. If the label is set and the gate finds no file it can read under `--target`
(directories `node_modules`, `dist`, `build`, `tests`, `docs`, `rules` and `design` do not count), it exits 1
with status `unsupported_stack`, no checks run, and `error` names the stack it detected (for example Swift)
and says that v1 covers only web. The readable extensions are `.jsx`, `.tsx`, `.css`, `.html`, `.vue` and
`.svelte`. The way out is the manual mode (Shared/Regras/Design-Primeiro.md, section "Fora da web"). Without
the label nothing changes: `skipped`. setwave reads exit 1 as red, so its hook needs no change.

## Polish

Phase 4 (the browser) is part of the gate, so a green gate proves the polish too. The gate cannot guess how to
build and serve the app, so the repo declares it in `design/polish.json` under `--target`:

```
{"command": "bash scripts/design-browser-gate.sh"}
```

The command runs in `--target` with `SETDESIGN_DIR` set to the plugin, so it can call the setdesign Playwright
gates (`states-shot`, `worst-case`, the polish loop; see `skills/browser-polish`). Exit 0 is the `polish` check
passing; anything else makes the whole gate `fail`, with the last 4000 characters of output as evidence.
`{"skip": "<reason>"}` is the explicit way out: the check passes with evidence `skipped: <reason>` and a warning.

When the label is set, the stack is web and phases 1 to 3 pass but there is no `design/polish.json`, the status is
`polish_not_run` and the exit code 1: the phases that ran are listed in `checks`, and `error` says what to add.
Never a silent pass. A `design/polish.json` that is not valid, or has neither key, is status `error`.

## Checks

When triggered, the gate runs these setdesign scripts against `--target`:

- `dna`: `scripts/dna_check.py`, the visual DNA is measured and approved.
- `blocks`: `scripts/block_origin.py`, every section has a real component origin.
- `slop`: `scripts/slop_check.py`, the ban list in `rules/banlist.md`.
- `polish`: the command of `design/polish.json`, the browser phase (section Polish).

Only sources marked "usar" in `docs/SOURCES.md` feed these checks.

## Worked example

```
$ python3 scripts/design_gate.py --issue 12 --labels story,interface --target ../app
{"schema":1,"status":"fail","issue":12,"triggered":true,"trigger":"label","checks":[{"name":"dna",...,"exit":0},{"name":"slop","script":"scripts/slop_check.py","exit":1,"evidence":"Hero.tsx:3: purple-gradient: ..."}],...}
$ echo $?
1
```
