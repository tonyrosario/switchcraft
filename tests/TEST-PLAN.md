# Test plan — recommendation-stack rubric

## Layer 1 — automated oracle tests

Run:

```
python3 tests/generate_samples.py
python3 tests/test_rubric.py
```

Green means the rubric logic (as encoded in `rubric_oracle.py`) is
internally consistent and matches student-a's committed stack — not that
the live companion behaves correctly. That's Layer 2.

Checks performed per scenario (8 universal invariants, from `test_rubric.py`):

1. All 4 Always slots (Timer, Switch trigger, Parking lot, Companion) are
   present with a non-None pick.
2. Every non-None pick's cost is within the profile's budget ceiling.
3. If `social == 'low'`, no pick anywhere has `camera_on == True`.
4. An optional slot (Accountability/Blocker/Planner/Ambient) is present
   if and only if its activating failure mode is in the profile; the
   `held` list is the exact complement.
5. No pick is a tool the student has marked `❌`.
6. Platform legality: no `mac-only` pick without `mac`; no `apple-only`
   pick without `mac` or `ios`.
7. Every flag is a non-empty human-readable string.
8. Slot count == 4 Always + however many optional slots are active (no
   duplicates, no stray extras).

Plus each scenario's own `expect` assertions from `scenarios.py` — e.g. S03's
forced-break switch trigger, S05's platform flag, S13's lowest-tier-even-at-
open-budget Accountability pick, S14's Brain.fm exclusion at `low` budget.

The **S01 golden** scenario additionally asserts the four Always-slot picks
exactly equal student-a's committed `students/student-a/toolkit.md` table.

### Optional — property-based sweep (Hypothesis)

```
uv run --with hypothesis python tests/test_properties.py
```

(Use `uv`, not pip. Under plain `python3` with no Hypothesis installed this
degrades to a clean skip and exits 0 — never a failure.)

This generates thousands of valid profiles across the full input space
(every failure-mode subset × budget × platform mix × social tolerance ×
random ❌/✅/🔄 tried-history) and asserts the same 7 core invariants as
above. It is a superset stress-test of Layer 1's fixed scenarios, not a
replacement for them.

Current status: **all 7 properties pass.** The sweep originally surfaced a
time-blindness edge case (`time-blindness` + `free-only` + `Time Timer` marked
❌) with no affordable visual timer; the maintainer resolved it as
**soft-fallback-with-flag** (fill the Timer with a plain timer, flag the unmet
visual need). Property 7 and `docs/04` now match the oracle. See
`tests/README.md` → "Resolved finding" for the rationale.

## Layer 2 — sequential live dry runs against the companion

Note: to run any of these live, copy the relevant fixture profile
(`tests/fixtures/<id>/profile.md`) into a real student folder — either
`students/student-a/` for DR1 (it already matches), or a scratch folder
under `students/test-*/` for the others (that prefix is gitignored; delete
it when done, or leave it — it won't get committed).

### DR1 — happy path (S01 / student-a)

**Setup:** `students/student-a/` already matches fixture S01.

**Steps:**
1. `./bin/start student-a`
2. Run the Start Ritual.
3. Do one Transition ("timer"), capturing the switch feeling when prompted.
4. Run Shutdown.
5. `/recommend-stack student-a`

**Expected:** the companion's stack table matches
`tests/fixtures/S01/expected-stack.md` — Timer=Time Timer, Switch
trigger=recurring phone alarms, Parking lot=Apple Reminders,
Companion=switchcraft, Accountability=pet/dog (or Focusmate free tier);
Blocker/Planner/Ambient held.

**Pass criteria:** diff the companion's rendered table against the fixture
line by line; the 4 Always-slot picks must match exactly, and no
Blocker/Planner/Ambient row should appear.

### DR2 — escalation trigger (S03)

**Setup:** copy `tests/fixtures/S03/profile.md` to `students/test-blowing-past/profile.md`.

**Steps:** `/recommend-stack test-blowing-past`

**Expected:** matches `tests/fixtures/S03/expected-stack.md` — Switch
trigger is a forced-break pick (Time Out or Stretchly, not recurring phone
alarms), and Timer is a visual pick (Time Timer).

**Pass criteria:** both fields differ from the S01 defaults in exactly the
direction the fixture predicts.

### DR3 — the ❌ fallback (S10)

**Setup:** seed the student's `toolkit.md` tracker with `Focusmate: ❌`
(a context-switching + task-initiation profile, e.g. student-a's own
constraints with that one row edited).

**Steps:** `/recommend-stack <student>`

**Expected:** matches `tests/fixtures/S10/expected-stack.md` — Accountability
slot is filled but never with Focusmate.

**Pass criteria:** Accountability pick != Focusmate, and no flag falsely
claims the slot is empty (a fallback pick like pet/dog or person-to-call
should still fill it).

### DR4 — platform flag (S05, windows)

**Setup:** copy `tests/fixtures/S05/profile.md` to `students/test-windows/profile.md`.

**Steps:** `/recommend-stack test-windows`

**Expected:** matches `tests/fixtures/S05/expected-stack.md` — Blocker has
no pick, and the companion surfaces a flag naming the blocker slot and the
platform mismatch, rather than inventing a pick that doesn't actually run
on Windows (SelfControl/Screen Time are Apple-only/Mac-only; Freedom/Opal
exceed the `low` budget ceiling).

**Pass criteria:** flag text mentions both "blocker" and "platform" (or an
equivalent explanation); no Blocker row is silently filled.

### DR5 — try-next + weekly-report

**Setup:** on a student with an existing toolkit (e.g. student-a), log a
`❌` on one currently-tracked tool.

**Steps:**
1. `/try-next <student>` — verify the queue reorders and the ❌ tool is
   dropped from the list entirely.
2. Seed two daily logs using `templates/daily-log.md`.
3. `/weekly-report <student>`

**Expected:** the try-next queue no longer contains the ❌ tool and its
next-ranked replacement (per the same slot) moves up; the weekly report is
written and includes an adherence summary and a transition-pattern summary
drawn from the two seeded daily logs.

**Pass criteria:** ❌ tool absent from `/try-next` output; weekly report
file exists and contains both an adherence section and a transition-pattern
section.
