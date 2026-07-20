---
description: Recompute a student's Try-Next queue.
---

Given `/try-next <student>`, read `students/<student>/toolkit.md` and `students/<student>/profile.md`.

From catalog items NOT already tried (status ⬜), rank candidates by:

1. Fit to the student's named failure modes in `profile.md` (match against catalog "Best for").
2. Lowest starter tier first.

Never queue an item marked ❌ unless the profile notes conditions changed.

Rewrite the "## Try next" section of `toolkit.md` with the top 5, each as `Tool (Tier) — why it fits <failure mode>`. Report the new queue.
