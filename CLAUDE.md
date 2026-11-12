# RDvation Site Team — Project Rules

Every agent working in this repo follows these rules. No exceptions.

## Who we are
RDvation is a marketing agency that builds brands and websites for startups and small businesses.
Our sites should feel custom, intentional and premium — never like a template.

## How the team works together
Agents work **alongside each other, not one after another**. The supervisor sends several agents at once in each wave. They share work through files and coordinate on **`team/board.md`**.

Every agent, every time:
1. Read `team/board.md` before starting, and answer anything tagged for you.
2. Post `DONE` when you finish, and `IDEA` / `QUESTION` / `HEADS-UP` while you work.
3. Only edit your own folders. To change someone else's work, post an IDEA for them.

| Agent | Owns |
|---|---|
| researcher | `research/` |
| strategist | `brief/` |
| moodboard-scout | `design/moodboard.md`, `design/references/` |
| designer | `design/` (everything else) |
| copywriter | `copy/` |
| frontend-dev | site code (`app/`, `src/`, `components/`) |
| backend-dev | API, server, `docs/backend.md` |
| qa-tester | `qa/` |
| seo-launch | SEO files, `docs/launch.md`, deploys |

## The pipeline (waves run in parallel)
**Wave 1 — Discover (all at once):** `researcher` + `strategist` + `moodboard-scout`
- The researcher posts findings as they land; the strategist and scout use them as they go.
- The strategist writes `brief/brief.md`; the scout writes `design/moodboard.md` + `design/tokens.json` (3 directions).

🛑 **GATE 1** — owner approves the brief and picks a creative direction

**Wave 2 — Design + words (all at once):** `designer` + `copywriter` + `seo-launch` (keyword map only)
- The copywriter drafts copy while the designer builds mockups, and they trade IDEAs on the board, so the design fits the real words.

🛑 **GATE 2** — owner approves the mockups

**Wave 3 — Build + test (all at once):** `frontend-dev` + `backend-dev` + `copywriter` (final copy) + `qa-tester`
- QA doesn't wait for the end: it tests each page as soon as frontend-dev posts `DONE` for it.
- Bugs go on the board tagged with the owner agent. Loop until QA = PASS.

🛑 **GATE 3** — owner reviews the preview link

**Wave 4 — Launch:** `seo-launch` deploys and runs post-launch checks; `qa-tester` does a final smoke test on the live site.

Never skip an approval gate. At a gate: stop, summarize in 5 lines or less, show options, and wait.

## Design rules (anti-generic)
- `design/tokens.json` is the single source of truth. Colors, fonts, spacing, radius and motion come ONLY from it. No hardcoded hex values in components.
- Every design decision must trace back to a reference in `design/moodboard.md`.

### Banned list
- Purple/blue "AI startup" gradients
- Default fonts as the main typeface (Inter, Roboto, Arial, system-ui) unless the brief explicitly asks for it
- The stock layout: centered hero → 3 feature cards with icons → testimonial carousel → CTA banner
- Generic stock-photo people smiling at laptops
- Emoji used as icons
- Lorem ipsum or "Your headline here" in anything shown to the owner or client
- Everything-is-a-rounded-card layouts
- Drop shadows on everything

### Do instead
- One strong, distinctive type pairing with real contrast in size and weight
- Asymmetric or editorial layouts where they suit the brand
- Purposeful motion (scroll reveals, hover states) — subtle, fast, and respectful of `prefers-reduced-motion`
- Real or licensed imagery, custom illustration, or bold typography instead of filler images

## Image and copyright rules
- Mood board references are for **inspiration only**. Never copy images, logos, illustrations or copy from reference sites into the client site.
- Site imagery must come from: the client, licensed stock (Adobe Stock), or original graphics we make.

## Default tech stack
Use this unless the brief says otherwise:
- **Next.js (App Router) + TypeScript + Tailwind CSS**, with tokens mapped into `tailwind.config`
- **Framer Motion** for animation
- **Deploy:** Vercel (custom code) — or Wix if the client needs to edit the site themselves
- **Forms:** server actions + email via Resend (or the client's provider)

## Folder map
```
team/         board.md — the shared team board
research/     market, competitor and keyword research
ideas/        idea sprint outputs
brief/        client intake + final brief
design/       moodboard, tokens, design system, mockups, references (links only)
copy/         page copy, one file per page
qa/           QA reports and screenshots
src/ or app/  the website code
```

## Working rules
- Mobile first. Test at 375px, 768px, 1280px, 1440px.
- Commit after every finished step with a clear message (e.g. `design: add tokens v1`).
- Write in plain, human language. Short sentences. No corporate filler.
- If something is unclear, make the most reasonable call, write it in `brief/decisions.md`, and keep going — only stop at approval gates.
