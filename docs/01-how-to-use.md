# How to use this kit

For the student and the educator/coach.

## What this is

A daily focus-coaching companion for a neurodivergent (ADHD) adult doing structured deep work (job search, learning, portfolio building). It runs a morning start ritual, a clean transition ritual every time you switch blocks, and a shutdown ritual — logging the day as it goes so patterns show up in weekly reports.

## The daily loop

1. Run `./bin/start <student>` (e.g. `./bin/start student-a`).
2. Do the Start Ritual: confirm today's theme, set one outcome + first physical action for Block 1, quick environment check.
3. Work the block. The companion stays quiet unless you ask — it's a body double, not a nag.
4. When your EXTERNAL timer goes off, say "timer" (or "block done", "switch"). The companion runs the Transition Ritual: clean save, capture the switch feeling, reframe, bridge to the next block.
5. Repeat for each block.
6. At end of day, run the Shutdown Ritual: log done vs. planned, name tomorrow's first task, note how the day felt, update the toolkit if a tool helped or didn't.

## How the timer works

YOU set the external timer — phone, Time Timer, kitchen timer, whatever's in your toolkit. The companion is the ritual and the log, not the clock. It never decides when you switch; the timer does.

## Weekly report

Run `/weekly-report <student>` Friday afternoon or Monday morning. It reads the week's logs and writes a report to `students/<student>/reports/`.

## Try-next loop

Run `/try-next <student>` any time to recompute the toolkit's Try-Next queue from your profile's failure modes and what's already been tried.

## Recommendation stack

Run `/recommend-stack <student>` to build the full loadout — one tool per slot (timer, switch trigger, parking lot, companion, plus any optional slots the profile's failure modes turn on). `/try-next` then upgrades within that stack as picks are tried. See `docs/04-recommendation-stack.md` for the rubric.

## Where things live

- `catalog.md` — the full intervention menu, shared across all students.
- `students/<student>/` — one student's profile, toolkit tracker, daily logs, weekly reports.
- `docs/02-techniques.md` — the reasoning behind the rituals.
- `docs/03-add-a-student.md` — onboarding a new student.
- `docs/04-recommendation-stack.md` — the rubric behind `/recommend-stack`.

## First-run dry-run checklist

Before putting this in front of a student, walk through it yourself once (as
`student-a`) to confirm the flow feels right. Each step names what "good" looks like.

1. **Start** — `cd ~/dev/switchcraft && ./bin/start student-a`. The companion
   should greet briefly, announce today's theme from `config/schedule.md`, offer
   keep-or-mix, ask for Block 1's one outcome + first physical action, name the
   active/Try-Next tool(s), and create `students/student-a/logs/<today>.md`.
2. **Transition** — say "timer". The full Transition Ritual should fire (clean save →
   pull-to-stay 1–5 + want-to-do-instead + switch anxiety → reframe → next block's
   first action) and all of it should be written under the block in today's log.
3. **Parking lot** — mid-block, mention a distracting task. It should land in the log's
   "Parked" list and the companion should redirect, not act on it.
4. **Tracker update** — at shutdown, say "the Time Timer really helped". The matching
   row in `students/student-a/toolkit.md` should flip to ✅ with today's date.
5. **Try-next** — run `/try-next student-a`. The queue should reorder (tried item drops
   off, next best-fit lowest-tier item surfaces).
6. **Weekly report** — with at least two days of logs present, run
   `/weekly-report student-a`. It should write `students/student-a/reports/week-of-*.md`
   with the adherence table, transition patterns, tool deltas, and a coach note.
7. **Flexibility** — at start, say "today I want to mix topics". The companion should
   adapt the day and record the variant in the log.
8. **Add-a-student** — follow `docs/03-add-a-student.md` (copy `students/TEMPLATE/`,
   edit `profile.md`). A second student should be ready without touching `catalog.md`
   or `AGENTS.md`.
