---
description: Aggregate a student's week of daily logs into a weekly report.
---

Given `/weekly-report <student>` (default to the current session's student if omitted), read `students/<student>/logs/*.md` for the current week (Mon–Fri) and write `students/<student>/reports/week-of-<Monday>.md` from `templates/weekly-report.md`.

Fill every section by reading the logs:

- **Adherence table** — count blocks planned vs completed per day.
- **Transition patterns** — mine the per-block Transition entries for the hardest switches, recurring "wanted to do instead" answers, recurring switch anxieties, and average pull-to-stay by block.
- **Wins / outputs shipped** — pull from each block's "Done" line.
- **Tool experiments this week** — summarize the deltas in `students/<student>/toolkit.md` (new ✅/❌, what's now being tried).
- **One adjustment for next week** — propose exactly ONE concrete change.
- **Coach note** — 2–3 sentences for the educator.

Framed as the Monday-noon deliverable — can be run at Friday review or Monday start. Keep it concrete and short.
