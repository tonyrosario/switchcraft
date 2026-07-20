---
description: Build a personalized recommendation stack for a student from the rubric.
---

Given `/recommend-stack <student>` (default to the current session's student), read `students/<student>/profile.md` (failure modes + Constraints), `students/<student>/toolkit.md` (what's already tried), `catalog.md`, and `docs/04-recommendation-stack.md`.

Apply the rubric:

1. Fill the four Always slots: Timer, Switch trigger, Parking lot, Companion.
2. Switch on optional slots (Accountability, Blocker, Planner, Ambient) per the student's dominant + secondary failure modes, per the decision tree in `docs/04-recommendation-stack.md`.
3. Prune by the student's Constraints — budget ceiling caps picks to Free/T1 if free-only; platform mismatches rule out Apple-only or Mac-only tools; low social tolerance rules out camera-on/hosted options in favor of silent-presence ones.
4. For each active slot, pick the lowest-tier option that isn't already logged ❌ in the toolkit tracker.

Write (create or replace) a "## Recommendation stack" section in `students/<student>/toolkit.md`, positioned ABOVE the "## Try next" section, as a table:

`| Slot | Pick | Tier | Why |`

Include only slots that are active (all four Always slots, plus any optional slots that switched on).

Then briefly explain the stack in prose — one line per slot on why it fits — and note that `/try-next` handles escalations within slots (it doesn't change what's in the stack, just upgrades a slot's pick when the current one is tried and logged ❌ or not enough).
