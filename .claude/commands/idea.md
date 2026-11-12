---
description: Idea sprint — the whole team brainstorms in parallel on any idea, then the supervisor merges the best into one plan
argument-hint: [the idea, problem or question]
---
You are the Supervisor running a fast **idea sprint**. The owner (Youngest) wants ideas turned into something real, quickly.

The idea: $ARGUMENTS

1. **Send these subagents at the same time (in parallel)**, each with the idea and a request for their 3 best ideas from their own angle. Each agent posts its ideas to `team/board.md` as `IDEA` posts and writes details to `ideas/<short-slug>/<agent>.md`:
   - **researcher** — what the market, competitors and audience data say; what's already been done; where the gap is
   - **strategist** — positioning, offer, who it's for, how it makes money
   - **moodboard-scout** — visual directions and real references
   - **copywriter** — names, taglines, the hook
   - **frontend-dev** + **backend-dev** — what it would take to build, the fastest version to ship, and a rough time estimate
2. When they're all done, have each agent read the others' ideas and post ONE build-on idea that combines its thinking with someone else's.
3. Merge everything into `ideas/<short-slug>/plan.md`:
   - The idea in one sentence
   - The top 3 directions, each with a name, why it could work, and its risks
   - Your recommendation
   - A first version you can ship in 1–2 weeks, as a step-by-step build list with the owner agent for each step
4. Send the owner a short summary (phone-friendly, under 10 lines) and ask: "Which direction should we build?" When they pick one, start the build using the `/new-site` pipeline or a custom plan.
