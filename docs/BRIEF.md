# setdesign brief

This is the owner's brief (2026-12-18). The plan and every issue must trace back to it. It states what setdesign must do, not how.

## Goal

Interface work by agents goes through design first. Before any code is written, the design is certain. setdesign is the Swiss Army knife of design, with gates, the way setwave is the Swiss Army knife of development.

## Hard constraints

1. **Seamless.** The owner's flow does not change: they keep asking for setwave. setdesign is the engine underneath. When an issue has interface work, its gates run inside the setwave loop. No second command to remember.
2. **Design before code.** No JSX, CSS or component code before the design direction is approved by the owner.
3. **Gates, not advice.** Each phase ends in a check that can fail, with evidence a reviewer can open. A phase that only gives guidance is not done.
4. **Stack-honest.** The first target is web (React, Tailwind). Other targets (SwiftUI, terminal UI) are out of scope until the web path is proven.
5. **Third-party sources are verified first.** Every site, library and skill named below was named by the owner and is not yet verified here. Before the plan depends on one: confirm that it exists, its license, how an agent consumes it, and what happens when it is offline.

## Phase 1: take the visual DNA before writing code

Asking for a style by adjective ("minimalist", "premium", "elegant") leaves any model too much room to guess. The first step gives it good reference for typography, spacing, hierarchy and motion before any line of JSX.

- inspora.design: curated catalog of sites, logos and app icons, to choose a real visual direction.
- uizze.com: library of real references of apps, fonts and icons, organized to feed coding agents.
- Skill extract-taste: recreates the typography, layout, components and animation of a visual reference on a live canvas, so the agent can study the structure before it implements.

Outcome: the agent sees the reference taken apart into real measures and patterns, and stops guessing margin, contrast and font weight.

## Phase 2: build with Lego blocks of real components

Writing CSS and complex components from scratch is where an agent slips most. This phase replaces the blank page with tested, well finished component code. The agent fits and adapts it to the product.

- shadcn/ui: clean foundation, for consistency in the basic components.
- beautifului.dev, beui.dev, rareui.com: modern interface blocks, to build sections without a generic layout.
- paneloui.com: 45 dashboard components, pages and charts in React and Tailwind.
- affectui.com: single-file React screens prepared for agents, for AI and SaaS products.
- transitions.dev: micro-interactions and transitions, so the interface answers click and scroll naturally.

Outcome: the agent's work is integration and fine adjustment, where it errs least.

## Phase 3: load design skills and cut AI slop at the root

Even with good components, an agent decorates too much if nothing stops the classic AI habits. This phase loads finishing skills and a direct ban list in the project rules.

- taste-skill (@LexnLin): art direction, use of reference images, final check in the browser.
- impeccable (@pbakaus): 24 steering commands and 62 deterministic rules that detect generic AI visuals.
- Design engineering and animation skills (@emilkowalski): transition rhythm and real interface behavior.
- revenue-centric-design (@heliocosta): product design, conversion and behavioral science for SaaS.
- make-interfaces-feel-better (@jakubkrehel): details the eye catches at once, such as concentric radius on nested borders, optical alignment and tabular numbers in tables and metrics.
- web-interface-guidelines (@vercel): keyboard navigation, visible focus, decent click areas.

Ban list for the project rules file (idea credited to @hewarsaber):

- purple gradient
- a row of 3 feature cards
- tiny uppercase text above every title
- pulsing icon
- glowing text
- emoji spam and Lucide icon spam
- fake dashboard in the hero
- wall of text
- worn-out fictional names such as Sarah Chen or Marcus Chen

## Phase 4: stress and finish in a real browser

The last phase takes the review out of the terminal and into a real browser, before any deploy.

- Loop of 5 skills at aiforui.dev/polish (@emilkowalski): break the screen with worst-case data (huge text, empty lists, broken numbers), remove layout shift on load, check behavior on mobile, review the animations, clean visual edges.
- Screenshots of every state in the browser: the agent opens the browser, takes a screenshot of all relevant states of the screen, and fixes the defects that show in the image before it calls the task done.

## Principle

A good interface from AI does not come from a magic prompt on a blank page. It comes when real reference, ready component code, a block against visual excess and review in the browser are inside the flow.

## First proof

The pilot is a real redesign run end to end through setdesign inside setwave: the owner's personal site and its product legal pages (privacy policies, terms). setdesign is proven when that pilot passes all four gates with the owner approving the direction before code.

## Out of scope for the first version

- Running without setwave.
- Non-web targets.
- Hosting or mirroring third-party component code in this repository.
