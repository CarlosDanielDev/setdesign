---
name: fix-until-clean
description: Use after a change is implemented and before calling it done, to have an independent reviewer check the diff and the browser evidence, reproduce each blocker with a failing check, fix it, and re-review, for at most 3 rounds, then report what is still unresolved.
---

# fix-until-clean: review, reproduce, fix, re-review, at most 3 rounds

The agent that wrote a change is the worst judge of it. This skill hands the change to an independent
reviewer, turns every blocker into a failing check before touching code, and stops after 3 rounds even
if blockers remain. It never calls the work done while a blocker is open.

## The loop

1. **Start the ledger.** `python3 scripts/fix_loop.py start --author "<who wrote the change>"`.
   It writes `design/fix-loop.json` (change it with `--state FILE`).
2. **Independent review.** Give the diff, and for interface work the screenshots of every state
   (`design/shots/`), to a reviewer that did not write the change: a fresh subagent with no memory of
   the implementation, or a review tool. Ask it for blocking findings only, each with an id and a
   summary, as a JSON list `[{"id": "B1", "summary": "..."}]`, or `[]` when there is none. Record it:
   `python3 scripts/fix_loop.py review --reviewer "<reviewer name>" --findings <file>`.
3. **Reproduce each blocker.** Before any fix, write a check that fails because of the blocker: a unit
   test, a Playwright assertion, or a gate (`design_gate.py`, the browser-polish steps). Run it and
   record the failure:
   `python3 scripts/fix_loop.py reproduced B1 --check "<command>" --exit <code>`.
   If the check passes, the blocker is not reproduced: send it back to the reviewer instead of fixing.
4. **Fix, then prove it.** Change the code, rerun the same check, and when it passes record
   `python3 scripts/fix_loop.py fixed B1`.
5. **Re-review.** When every blocker of the round is fixed, go back to step 2. The new review is the
   next round.
6. **Stop.** The loop ends when a review finds no blocker (`clean`), or after the review of round 3
   still finds blockers (`unresolved`). Run `python3 scripts/fix_loop.py status`: exit 0 only when
   clean.

## Rules the ledger enforces

- A review by the author is refused.
- A blocker cannot be marked fixed before it was reproduced by a check that failed.
- A new review is refused while a blocker of the current round is not fixed.
- There is no round 4, and nothing changes after the loop ends.

## Reporting

- `clean`: say in which round it became clean, and attach the ledger summary.
- `unresolved`: list every remaining blocker with its summary and whether a check reproduced it.
  Say the work is **not done**. Do not hide, downgrade or "accept" a blocker yourself; only the owner
  decides what happens next.
- Never write "done", "clean" or "ready" while `status` exits 1.

## Out of scope

Deciding the design (phases 1 to 3) and deploying.
