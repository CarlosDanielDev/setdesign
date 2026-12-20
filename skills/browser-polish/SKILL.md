---
name: browser-polish
description: Phase 4 of setdesign. Use before calling interface work done and before any deploy, to stress the screen in a real browser with worst-case data, layout shift, mobile, animation and edge checks, and to attach a named screenshot of every state to the PR.
---

# browser-polish: stress and finish in a real browser

The last phase takes the review out of the terminal. The agent opens Chromium through Playwright, breaks
the screen on purpose, and fixes what shows up before it says "done". The loop is setdesign's own: the
external loop named in the brief (aiforui.dev/polish) is excluded in `docs/SOURCES.md`, so nothing is
taken from it.

## The loop (5 steps)

Run `npx playwright test tests/browser-polish`. Each step returns a list of problems; empty means pass.

1. **Extreme data.** The states `worst-case-text`, `worst-case-number` and `empty` must not overflow
   their box or the viewport (`findOverflows` in `scripts/browser/polish.js`).
2. **Layout shift on load.** Cumulative layout shift of the `populated` state stays at 0.1 or less
   (`PerformanceObserver` of type `layout-shift`).
3. **Mobile.** At 375x667 the `mobile` and `worst-case-text` states have no horizontal overflow and no
   interactive target smaller than 24x24 px (`smallTargets`).
4. **Animation.** No transition or finite animation longer than 1000 ms; with reduced motion on, no
   endless animation keeps running (`motionProblems`, `infiniteMotion`).
5. **Visual edges.** No text clipped without an ellipsis and no box cut by the viewport edge (`edgeProblems`).

## The gates

- `npx playwright test tests/states`: gate `states-shot`. One full-page screenshot per state in
  `scripts/browser/states.json` (`populated`, `empty`, `loading`, `error`, `worst-case-text`,
  `worst-case-number`, `mobile`), written to `design/shots/<state>.png`. Fails when a state is missing.
- `npx playwright test tests/worst-case`: gate `worst-case`. Long text or a huge number breaks the layout
  in the browser, so the gate fails.
- `python3 scripts/check_shots.py <PR>`: the PR shows every state as `![<state>](url)`. Attach the
  screenshots to the PR body or a comment, each one with the state name as alt text.

## Pointing it at the project

- `BASE_URL=http://localhost:3000` runs the gates against a running app instead of the bundled fixtures.
- `STATE_URL="/orders?state={state}"` tells the gates how to open each state (default `?state=<name>`).
- `SHOTS_DIR` changes where screenshots go.

The app must be able to show each state on demand. If a state cannot be reached, report it to the owner;
do not skip it.

## Self-test

The bundled fixtures under `tests/fixtures/browser/` have a `good` and a `bad` page. Each step must pass
the good page and fail the bad one, so a gate that can no longer fail is itself a failing test.

## Fixing what the browser shows

The loop above has no bound of its own. Fix its defects, and the defects a reviewer finds in the
screenshots, with [`fix-until-clean`](../fix-until-clean/SKILL.md):

1. An independent reviewer, not the agent that built the screen, looks at the diff and the screenshots
   of every state and lists the blockers.
2. Each blocker becomes a failing check first (a Playwright assertion, a gate, or a new test), then the fix.
3. Re-review after the fixes. At most 3 rounds, tracked with `python3 scripts/fix_loop.py`.
4. If round 3 still finds blockers, report them as unresolved and say the work is **not done**. Never
   call the screen finished while `fix_loop.py status` exits 1.

## Out of scope

Deploy.
