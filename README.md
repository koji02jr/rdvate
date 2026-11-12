# RDvation Site Team

An AI website team you run from your phone: a researcher, strategist, mood board scout, designer, copywriter, frontend dev, backend dev, QA tester and SEO/launch agent — all run by a supervisor that stops for your approval at 3 key points.

## The team
| Agent | Job | Output |
|---|---|---|
| Supervisor (`/new-site`) | Runs the team, checks quality, pings you at each gate | Updates for you |
| researcher | Market, audience, competitors, keywords — with sources | `research/` |
| strategist | Client notes → one-page brief | `brief/brief.md` |
| moodboard-scout | Finds 15–25 real references → 3 creative directions | `design/moodboard.md`, `tokens.json` |
| designer | Design system + page mockups | `design/` |
| copywriter | All headlines, page copy, CTAs, SEO text | `copy/` |
| frontend-dev | Builds the site from the design | site code |
| backend-dev | Forms, booking, CMS, store, email | backend + `docs/backend.md` |
| qa-tester | Tests mobile/desktop, speed, accessibility, links | `qa/report.md` |
| seo-launch | SEO, analytics, deploys preview → live | live site + `docs/launch.md` |

## How they work together
Agents run **side by side in waves**, not one after another:
- **Wave 1:** researcher + strategist + moodboard-scout → 🛑 you pick a direction
- **Wave 2:** designer + copywriter + SEO → 🛑 you approve the mockups
- **Wave 3:** frontend + backend + copy + QA (testing as pages land) → 🛑 you approve the preview
- **Wave 4:** launch + live check

They talk on **`team/board.md`**: posting DONE when they hand off, sharing IDEAs for each other, and asking the researcher QUESTIONs.

## Idea sprints
Got an idea (a new service, a product for Raba Dori, a client campaign)? Send:
```
/idea a subscription brand-refresh package for startups
```
The whole team brainstorms in parallel, builds on each other's ideas, and sends you one plan with a 1–2 week first version.

## One-time setup
1. Create a GitHub repo for each client site (or use this one as a template: on GitHub go to Settings → Template repository).
2. Push this starter kit into it.
3. Open the repo in Claude Code on the web (works from the Claude phone app).
4. Connect hosting: a Vercel account linked to GitHub (custom sites), or Wix (sites the client edits themselves).

## Start a new site from your phone
1. Open the client's repo in Claude Code.
2. Optional: fill in `brief/client-intake.md`.
3. Send:
   ```
   /new-site Bloom Studio — florist in Seattle, wants online orders and a wedding inquiry form. Warm, editorial, not cutesy. Their IG is @bloomstudio.
   ```
4. Leave it. You'll get a message at each approval gate:
   - **Gate 1:** pick a creative direction (A / B / C)
   - **Gate 2:** approve the mockups
   - **Gate 3:** approve the preview link → it goes live

## Customize
- **Banned list and rules:** `CLAUDE.md`
- **An agent's behavior:** edit its file in `.claude/agents/`
- **Pipeline order and gates:** `.claude/commands/new-site.md`
- **Idea sprints:** `.claude/commands/idea.md`
