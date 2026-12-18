# Third-party sources: audit

Audit date: 2026-12-18 (BRT). Issue: #2. Rule 5 of `docs/BRIEF.md`: a source with no clear license, or with no viable way for an agent to consume it, is excluded, with the reason.

How to read it:

- **Exists**: the official page or repo answered (HTTP 200) on the audit date.
- **License**: what the official page, repo or terms say. "Not verified" means the proof was not reachable; it never means "assumed OK".
- **Agent consumption**: how an agent gets the material (API, MCP, CLI, installable skill, or read-only in a browser).
- **Offline**: what still works with no network after install.
- **Use**: `use` (may enter the plan), `reference-only` (read for ideas, nothing copied into the repo), `exclude` (does not enter the plan).

No code or text from these sources was copied into this repo. `python3 scripts/check_sources.py` validates this file.

## Sources

| Source | Exists | License | Agent consumption | Offline | Risk | Use | Proof |
|---|---|---|---|---|---|---|---|
| inspora.design | yes | not verified: terms and pricing pages returned HTTP 429 (Vercel security checkpoint) to a plain client; only privacy page and robots.txt were readable; showcased work belongs to third parties | read-only in a browser; sign-in needed to save; no API, MCP or llms.txt found (llms.txt and /api also hit the checkpoint, so not verified) | no | no readable terms; third-party copyright on the showcased work; bot checkpoint blocks automation (not bypassed) | exclude | https://www.inspora.design/ ; https://www.inspora.design/robots.txt |
| uizze.com | yes | service terms: limited, revocable, non-transferable licence to use the service; downloadable materials carry their own licence; terms forbid scraping, bulk download and building a reference dataset; references are third-party screenshots | remote MCP at `https://uizze.com/mcp` (tools `find_ui_references`, `find_ui_materials`) with a bearer token; portable UI skill; paid access (R$ 49,90/month or R$ 399/year at audit) | no (remote MCP) | paid login and token dependency; revocable licence; no right to keep or redistribute references | exclude | https://uizze.com/terms ; https://uizze.com/docs ; https://uizze.com/pricing |
| aiforui.dev | yes | proprietary paid course (US$ 399 at audit, US$ 499 later); no open license on the site content | course and skills behind login; public page only describes them | no | paywall and login; content not licensed for reuse | exclude | https://aiforui.dev/ |
| aiforui.dev/polish | yes | page has no license; it points to the MIT repo `emilkowalski/skills` | read-only page; the workflow is installed from the repo: `npx skills@latest add emilkowalski/skills` | page: no; installed skills: yes | page text is not licensed; mapping of the 5-skill loop to repo skills not verified | reference-only (consume through the repo row below) | https://aiforui.dev/polish ; https://github.com/emilkowalski/skills |
| affectui.com | yes | MIT for the 75 free items (repo `flohoeller/affectui`, MIT); affectUI Pro is a separate paid license | shadcn CLI and an MCP server; one self-contained React file per item | yes after install (MCP needs network) | Pro items must not be used without purchase; the brief's "single-file screens" holds for free items only where marked free | use (free MIT items only) | https://www.affectui.com/ ; https://github.com/flohoeller/affectui ; https://www.affectui.com/license |
| beautifului.dev | yes | MIT, © 2026 Shane Levine | copy from the website; no CLI, registry, MCP or llms.txt found (llms.txt returned 404); public repo not verified | yes after copy | no machine-readable distribution; an agent would scrape a page | reference-only (promote to `use` if a registry or repo appears) | https://www.beautifului.dev/license ; https://www.beautifului.dev/ |
| beui.dev | yes | MIT for the public library (repo `starc007/ui-components`, MIT); beUI Pro has a separate paid license | shadcn registry (`npx shadcn@latest add @beui/<name>`), MCP server, llms.txt, installable skill (`npx skills add starc007/ui-components --skill beui`) | yes after install (MCP needs network) | depends on Framer Motion; Pro blocks are not covered by MIT | use (public MIT library only) | https://beui.dev/ ; https://github.com/starc007/ui-components/blob/main/LICENSE |
| rareui.com | not verified: home and robots.txt returned HTTP 429 (Vercel security checkpoint) | not verified; no official repo found in a GitHub search (only unrelated repos with similar names) | not verified | not verified | cannot confirm owner, license or distribution; the checkpoint was not bypassed | exclude (until a reachable official page or repo shows the license) | https://www.rareui.com/ |
| paneloui.com | yes | free components and free template: MIT (repo `raycanvas-ai/paneloui`, MIT); Pro: single-user license, no resale of the source | React components with an agent API (`agent.snapshot()`); install path not verified (repo expected) | yes after copy | the site lists 29 free components, the brief says 45 (the extra ones are probably Pro, not verified); Pro not usable without purchase | use (free MIT items only) | https://www.paneloui.com/legal/licence ; https://github.com/raycanvas-ai/paneloui |
| transitions.dev | yes | custom: the transitions and skills may be used in unlimited personal and commercial projects and modified; the library itself must not be redistributed as a competing product; tooling is MIT; some recipes are Pro only (repo `Jakubantalik/transitions.dev`, license file read) | CSS and React snippets, installable skill (`npx skills add Jakubantalik/transitions-dev`, older MIT repo), MCP, and `npx transitions-agent` (local scan, no AI, no account) | scan and pasted snippets: yes; MCP and hosted fixes: no | non-OSI license; the setdesign repo must not vendor the library; Pro recipes need a paid plan | use (free recipes, installed in the target project, never vendored here) | https://transitions.dev/terms ; https://github.com/Jakubantalik/transitions.dev |
| shadcn/ui | yes | MIT (repo `shadcn-ui/ui`) | CLI, MCP server and llms.txt | yes after install (MCP and registry need network) | none beyond normal dependency risk | use | https://ui.shadcn.com/docs/mcp ; https://github.com/shadcn-ui/ui |
| extract-taste (skill) | yes; the brief names no author; canonical repo found is `ibelick/skills` (many forks and copies exist) | MIT (`ibelick/skills`; `sickn33/agentic-awesome-skills` also MIT) | installable skill; measuring script needs Node 18+ and a Chromium browser; the skill says to continue by eye without Chrome | yes (skill and script run locally) | author attribution in the brief is missing; pin a commit; forks may drift | use (pin to the `ibelick/skills` commit) | https://github.com/ibelick/skills/tree/main/skills/extract-taste |
| taste-skill (@LexnLin) | yes; GitHub owner is `Leonxlnx`, not `@LexnLin` (X handle not verified) | MIT (repo `Leonxlnx/taste-skill`) | `npx skills add Leonxlnx/taste-skill --skill design-taste-frontend`; zip build; Claude and Codex plugin manifests | yes | repo layout changes fast (2.6.0 at audit); handle in the brief is spelled differently | use | https://github.com/Leonxlnx/taste-skill |
| impeccable (@pbakaus) | yes | Apache-2.0 (`pbakaus/impeccable`); keep LICENSE and NOTICE | Claude Code plugin and skill; local detector, "no LLM, no API key"; 24 commands | yes | the README now says 63 rules, the brief says 62 | use | https://github.com/pbakaus/impeccable |
| make-interfaces-feel-better (@jakubkrehel) | yes | MIT (`jakubkrehel/make-interfaces-feel-better`) | installable skill (a single `SKILL.md`) | yes | the local copy differs from upstream main (see local table) | use | https://github.com/jakubkrehel/make-interfaces-feel-better |
| web-interface-guidelines (@vercel) | yes | MIT (`vercel-labs/web-interface-guidelines`); the packaged skill in `vercel-labs/agent-skills` has no license file on the repo (GitHub license API 404), so only the MIT repo is cleared | rule text and a `command.md` in the repo; the packaged skill is `web-design-guidelines` in `vercel-labs/agent-skills` | yes after copy | the packaged skill path is not license-cleared; whether it fetches rules at run time was not verified | use (consume the MIT guidelines repo, not the unlicensed packaging) | https://github.com/vercel-labs/web-interface-guidelines |
| revenue-centric-design (@heliocosta) | yes (`heliocosta-dev/revenue-centric-design`) | custom: ideas belong to Richard (@richardrx), shared with permission; conditions: keep attribution, preserve the terms in any copy, never use for betting, casino or gambling products; GitHub shows "NOASSERTION" | installable skill (`SKILL.md` plus references) | yes after install | the brief credits the curator, not the author; field-of-use restriction does not fit a permissive open-source repo; not OSI | reference-only | https://github.com/heliocosta-dev/revenue-centric-design/blob/main/LICENSE |
| skills by @emilkowalski | yes (`emilkowalski/skills`, MIT, 66 k stars at audit) | MIT | `npx skills add emilkowalski/skills`; skills include `animate`, `break-ui`, `fix-layout-shift`, `review-animations`, `improve-animations`, `emil-design-eng` and others | yes | the paid course may carry extra skills that are not in the public repo (not verified) | use (public MIT repo only) | https://github.com/emilkowalski/skills |

## Excluded

| Source | Reason |
|---|---|
| inspora.design | No readable license (terms blocked by a bot checkpoint, not bypassed) and no agent consumption path found. |
| uizze.com | Consumption depends on a paid login and token; the license is limited and revocable, and the terms forbid keeping or redistributing references. |
| aiforui.dev | Paid course behind login; site content is not licensed for reuse. Its skills are used through the MIT repo `emilkowalski/skills`. |
| rareui.com | Not reachable: the security checkpoint returned HTTP 429, so existence, license and consumption could not be verified. Reopen if a reachable official page or repo appears. |

## Local skills

Observed on the audit machine. Paths are relative to `~/.claude`.

| Skill | File | Version | License | Note |
|---|---|---|---|---|
| impeccable | skills/impeccable/SKILL.md | 4.8.0 | Apache 2.0 | plugin copy at `plugins/marketplaces/impeccable` (4.8.0, origin `pbakaus/impeccable`) |
| make-interfaces-feel-better | skills/make-interfaces-feel-better/SKILL.md | none in front matter | not stated in file | content differs from upstream main on the audit date; treat as an unpinned copy |
| taste | skills/taste/SKILL.md | none in front matter | not stated in file | not `taste-skill`: it is a music-video creative-direction skill; `design-taste-frontend` is the nearest `taste-skill` relative (no version recorded) |
| ui-ux-pro-max | skills/ui-ux-pro-max/SKILL.md | 2.5.0 (plugin) | MIT (plugin LICENSE) | plugin copy at `plugins/marketplaces/ui-ux-pro-max-skill` |
| frontend-design | plugins/cache/claude-plugins-official/frontend-design/1.1.1/.claude-plugin/plugin.json | 1.1.1 | Apache 2.0 (plugin LICENSE) | plugin only; no copy in `skills/` (`frontend-design-direction` is a different skill) |
