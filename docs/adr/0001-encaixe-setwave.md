# ADR 0001: how setdesign plugs into setwave

- Status: Proposed (becomes Accepted when the owner approves; see "Decision")
- Date: 2026-12-18
- Parent: #1. Closes #3.

## Context

The brief (`docs/BRIEF.md:11`) says setdesign is the engine under setwave: the owner keeps asking for setwave, and an issue with interface work runs its design gates inside the setwave loop. No second command.

setwave already reads its orchestration from the repo it works on:

- `wave facts` builds the repo profile (`scripts/wave.py`, `cmd_facts`).
- The agent prompt names skills in order. The defaults live in `DEFAULT_SKILLS` (`scripts/wave.py:87`); a repo overrides them with `phases.agent_skills` in `.wave.json`.
- The gate comes from `gate_sources` (`scripts/wave.py:385`): `.wave.json` `gate` wins, then CI, then the manifest.

So there are two places to attach design: the skills the agent is told to use, and the gate that can fail.

## Options

### A. setdesign as a Claude Code plugin; setwave gets one hook

- setdesign ships the design skills and one internal gate entry point (placeholder name `setdesign gate <phase>`; no new public command, see #4), as a plugin.
- setwave gains a single hook: when an issue is marked as having interface work, the handoff adds the setdesign skills and the gate runs `setdesign gate` as one more gate command. No design logic inside setwave.
- Third-party material stays outside both repos: setdesign references sources by name, never mirrors their code (brief, "Out of scope").

### B. Bring the skills into setwave

- The design skills and gates move into setwave's `DEFAULT_SKILLS` and gate code.
- One repo to install. But setwave stops being generic: every repo pays for web-design logic, and setdesign becomes a folder, not a project.

## Decision (recommended: A)

Recommend A. It keeps setwave generic, keeps the "engine underneath" wording of the brief true, and lets setdesign version and ship on its own. B couples two release cycles for a web-only feature (the brief limits v1 to web).

Status stays Proposed until the owner approves. After approval, change the status line to Accepted in a follow-up commit.

## What changes in setwave (for A; implemented in #12, not here)

1. An "interface issue" signal: a label or a field in the issue body, read by setwave when it builds the handoff. Exact signal decided in #12.
2. `phases.agent_skills` for those issues gets the setdesign skills appended, using the existing override instead of a new mechanism.
3. The gate list for those issues gets `setdesign gate <phase>` appended, using the existing `gate` source order.
4. `wave facts` reports whether the setdesign plugin is installed, so a missing plugin fails loudly instead of silently skipping design.

Nothing else in setwave changes.

## Issues without an interface

Unchanged. No skills added, no gate added, no new command. This is the brief's seamless rule (`docs/BRIEF.md:11`) and the test for #12: a non-interface issue produces a byte-identical handoff and gate list.

## Consequences

- setwave depends on setdesign only through a documented gate command and a skill list, so either can change alone.
- If the plugin is absent, interface issues stop at the gate with a clear message (item 4), not at the code step.
- #4 is decided by the owner: MIT license, no new public command. The gate therefore runs as an internal entry point called by setwave, not as a command the owner types. The `setdesign gate` name in this ADR is a placeholder for that entry point.

## Not decided here

- License and command name: decided in #4 (MIT, no new public command); the LICENSE file lands with the skeleton in #5.
- Implementation in setwave: #12.
- Which third-party sources are usable: #2.
