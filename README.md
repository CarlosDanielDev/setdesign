# setdesign

**The design engine for agent-built interfaces: no code before the design is certain.**

setdesign is the design counterpart of [setwave](https://github.com/CarlosDanielDev/setwave). setwave drives a GitHub epic to merged pull requests behind gates. setdesign adds the gates that an interface must pass before, during and after the code: real visual reference, real component code, a ban list against generic AI visuals, and a review in a real browser.

**Status:** v0.1.0, MIT. The four phases, the gate entry point and the setwave hook exist and are tested; the first real redesign (the pilot, [#12](https://github.com/CarlosDanielDev/setdesign/issues/12)) is in progress and not yet merged or released. The brief is in [`docs/BRIEF.md`](docs/BRIEF.md).

## The idea in one screen

```
issue with interface work
        |
        v
 1. DNA        reference taken apart into measures: type, spacing, hierarchy, motion
        |      gate: direction approved by the owner, before any code
        v
 2. Blocks     real, tested component code; the agent fits and adapts
        |      gate: every section names the block it came from
        v
 3. Anti-slop  design skills loaded, ban list enforced
        |      gate: deterministic check, zero banned patterns
        v
 4. Browser    worst-case data, no layout shift, mobile, motion, edges
               gate: a screenshot of every relevant state, defects fixed
```

## What exists today

Each phase is a skill (the instructions) plus a gate (a script that can fail). Stdlib Python for phases 1 to 3; phase 4 runs in a real Chromium through Playwright.

| Phase | Skill | Gate |
|---|---|---|
| 1 DNA | [`dna-visual`](skills/dna-visual/SKILL.md) | `scripts/dna_check.py`: `design/dna.json` has the six measures and `approved_by` is filled by the owner (`scripts/dna.py measure`, `write`, `approve`) |
| 2 Blocks | [`blocks-fit`](skills/blocks-fit/SKILL.md) | `scripts/block_origin.py`: every section in `design/sections.json` names a block, its source, a pinned version and a file (`scripts/blocks.py add`) |
| 3 Anti-slop | [`slop-guard`](skills/slop-guard/SKILL.md) | `scripts/slop_check.py` against [`rules/banlist.md`](rules/banlist.md): prints `file:line: id: message`; `scripts/check_banlist.py` checks the list itself |
| 4 Browser | [`browser-polish`](skills/browser-polish/SKILL.md) | Playwright: `states-shot` (a screenshot of every state), `worst-case` (long text, huge numbers) and the polish loop (layout shift, mobile, motion, edges); `scripts/check_shots.py <PR>` checks the PR shows every state |

Fixing what phase 4 finds follows [`fix-until-clean`](skills/fix-until-clean/SKILL.md): an independent reviewer lists the blockers, each blocker gets a failing check before its fix, and the review repeats for at most 3 rounds. `scripts/fix_loop.py` keeps the rounds in `design/fix-loop.json` and refuses a 4th round, a fix with no failing check, and a review by the author. After round 3 with blockers left, `fix_loop.py status` exits 1 and lists them as unresolved. The ledger is not read by `design_gate.py`, so the setwave contract is unchanged.

Third-party sources are audited in [`docs/SOURCES.md`](docs/SOURCES.md): each is `use`, `reference-only` or `exclude`, with its license and proof. Only `use` sources feed the phases, and third-party code is referenced by name and version, never copied here. The setwave decision is in [`docs/adr/0001-encaixe-setwave.md`](docs/adr/0001-encaixe-setwave.md).

## How it fits setwave

The owner keeps saying "use setwave". When an issue touches an interface, the setdesign gates run inside the same wave, with no extra command to remember. An issue with no interface work is not affected.

The hook is small on purpose. setwave carries no design logic: a repo opts in with a `design_gate` field in its `.wave.json` (the folder setdesign is installed in), and `wave verify` then calls this plugin's entry point for every issue that has the `interface` label:

```
python3 scripts/design_gate.py --issue N --labels a,b --diff FILE --target DIR --plugin DIR
```

It runs the three checks (`dna`, `blocks`, `slop`) plus the repo's `polish` check, and prints one line of JSON (schema 1) and exits 0 for `pass` or `skipped`, 1 for anything else, so setwave reads exit 1 as red. Without the label the gate does not run (at most a warning when the diff touches UI files); without the `design_gate` field nothing changes. The full contract, with every status and the worked example, is [`docs/GATE-CONTRACT.md`](docs/GATE-CONTRACT.md).

## Limits of v1

- **Web only.** The gate reads `.jsx`, `.tsx`, `.css`, `.html`, `.vue` and `.svelte`. If the `interface` label is set and it finds none of them (a Swift-only project, for example), it fails closed with status `unsupported_stack` and exit 1, never an empty green, and points to the manual mode for work outside the web.
- **Phase 4 is the `polish` check, declared by the repo.** The gate cannot know how to build and serve your app, so the repo adds `design/polish.json` with `{"command": "..."}` (run in the target with `SETDESIGN_DIR` set to the plugin; it calls the Playwright gates of [`skills/browser-polish`](skills/browser-polish/SKILL.md)) or `{"skip": "<reason>"}`. A web `interface` issue whose phases 1 to 3 pass but that declares neither gets status `polish_not_run` and exit 1: never a silent green.
- The app under work must be able to show each state on demand (`?state=<name>` by default).
- Hooks (`hooks/`) and templates (`templates/`) are placeholders; nothing runs from them yet.

## Run the checks

```
python3 -m unittest discover -s tests -v
python3 scripts/check_sources.py
python3 scripts/validate_skills.py
python3 scripts/dna_check.py && python3 scripts/block_origin.py && python3 scripts/check_banlist.py && python3 scripts/slop_check.py
npx playwright test
```

These are the gate of this repo ([`.wave.json`](.wave.json)) and what CI runs on every pull request.

The owner keeps saying "use setwave". When an issue touches an interface, the setdesign gates run inside the same wave, with no extra command to remember. An issue with no interface work is not affected.
