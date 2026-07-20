# switchcraft

> The hard part was never the work. It's the *switch*.

A focus companion for neurodivergent brains that makes switching tasks painless — time-boxed work blocks, a clean-break transition ritual, and a personalized stack of ADHD focus tools. It pairs a durable intervention catalog with a per-student outcome tracker and a daily companion that runs the rituals and logs the day.

```
switchcraft/
  README.md                      ← you are here
  CLAUDE.md                      ← points Claude Code at AGENTS.md
  AGENTS.md                      ← the companion's brain: rituals, guardrails
  bin/start                      ← ./bin/start <student> launches a session
  catalog.md                     ← shared intervention menu (timers, blockers, body-doubling, ...)
  config/schedule.md             ← default themed weekly schedule
  students/
    TEMPLATE/                    ← skeleton for a new student
      profile.md                ← snapshot, failure modes, environment
      toolkit.md                ← tracker + try-next queue
      logs/                     ← daily logs land here
      reports/                  ← weekly reports land here
    student-a/                  ← seeded example student
  templates/
    daily-log.md                ← shape of a day's log
    weekly-report.md            ← shape of a week's report
  .claude/commands/
    weekly-report.md            ← /weekly-report <student>
    try-next.md                 ← /try-next <student>
    recommend-stack.md          ← /recommend-stack <student>
  docs/
    01-how-to-use.md            ← daily quickstart
    02-techniques.md            ← the why behind each ritual
    03-add-a-student.md         ← onboarding steps
    04-recommendation-stack.md  ← rubric for building a personalized tool stack
```

## Quick start

```
./bin/start student-a
```

## The three pieces

- **Catalog** (`catalog.md`) — every tool worth trying (timers, blockers, body-doubling, scheduling, ADHD-specific apps, ambient/sensory), tiered by how much commitment they cost.
- **Tracker + try-next** (`students/<name>/toolkit.md`) — what's been tried, what worked, and a ranked queue of what to try next, matched to that student's failure modes.
- **Companion** (`AGENTS.md`, run via `bin/start`) — the daily persona: Start Ritual, Transition Ritual, in-block support, Shutdown Ritual.

Personalizing across the catalog: run `/recommend-stack <student>` to build a full tool loadout (one pick per slot) from a student's failure modes and constraints — see `docs/04-recommendation-stack.md`.

## Adding a student

See `docs/03-add-a-student.md`.

For daily use, see `docs/01-how-to-use.md`. For the reasoning behind the rituals, see `docs/02-techniques.md`.

## License

switchcraft is split-licensed:

- **Software** — the `bin/` scripts and `.claude/` harness configuration — is licensed under the **MIT License** (`LICENSE`).
- **Written content** — everything under `docs/`, plus `catalog.md`, `AGENTS.md`, `config/`, `templates/`, `students/TEMPLATE/`, and this README — is licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)** (`LICENSE-docs`). Share and adapt freely, including commercially, with attribution.

Per-student data under `students/<name>/` (real profiles, logs, reports) is yours — not covered by either license and not intended for redistribution.
