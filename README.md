# setdesign

**The design engine for agent-built interfaces: no code before the design is certain.**

setdesign is the design counterpart of [setwave](https://github.com/CarlosDanielDev/setwave). setwave drives a GitHub epic to merged pull requests behind gates. setdesign adds the gates that an interface must pass before, during and after the code: real visual reference, real component code, a ban list against generic AI visuals, and a review in a real browser.

**Status:** planning. Nothing is built yet. The brief that the plan must satisfy is in [`docs/BRIEF.md`](docs/BRIEF.md).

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

## How it fits setwave

The owner keeps saying "use setwave". When an issue touches an interface, the setdesign gates run inside the same wave, with no extra command to remember. An issue with no interface work is not affected.
