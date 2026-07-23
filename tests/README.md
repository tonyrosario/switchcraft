# Recommendation-stack test harness

Pure Python 3 standard library. No pip installs, no third-party deps.
Deterministic — nothing here calls `datetime.now()` or `random`; anything
date-shaped uses the fixed constant `rubric_oracle.FIXED_TODAY`.

## Run it

```
python3 tests/generate_samples.py   # (re)writes tests/fixtures/<id>/*
python3 tests/test_rubric.py        # asserts, prints a PASS/FAIL table, exits non-zero on failure
```

## Two layers (plus an optional property layer)

- **Layer 1 — the oracle.** `rubric_oracle.py` is a from-scratch re-encoding
  of `docs/04-recommendation-stack.md` and `catalog.md` as deterministic
  functions (`recommend_stack`, `try_next`). `scenarios.py` is a combination
  matrix (see `SCENARIOS` for the current case count and IDs) covering every
  failure mode, budget ceiling, platform mix, social tolerance, and the
  ❌-exclusion rule. `test_rubric.py` runs the oracle against every scenario
  and checks 8 universal invariants plus each scenario's specific
  expectation. This layer never touches the live `/recommend-stack` or
  `/try-next` companion commands — it only proves the *rubric logic itself* is
  internally
  consistent and matches student-a's committed `toolkit.md` stack (the S01
  golden case).

- **Optional property layer (Hypothesis).** `test_properties.py` generates
  thousands of *valid* profiles across the whole input space and asserts the
  same invariants hold on every one. It is fully optional and self-contained:

  ```
  uv run --with hypothesis python tests/test_properties.py   # preferred (uv, NOT pip)
  python3 tests/test_properties.py                           # clean skip if Hypothesis absent (exit 0)
  ```

  Under plain `python3` with no Hypothesis installed it prints a one-line
  skip notice and exits 0 — it is never a hard failure. No pytest dependency:
  each `@given` property is called directly from `__main__`.

  **Resolved finding:** the property sweep originally surfaced a time-blindness
  edge case (`failure_modes=['time-blindness'], budget='free-only',
  tried={'Time Timer':'❌'}`) where no affordable visual timer exists. The
  maintainer chose **soft-fallback-with-flag** as canonical: fill the Timer with
  a plain timer so the student always has one, and flag the unmet visual need.
  Property 7 and `docs/04` now match the oracle; all 7 properties pass.

- **Layer 2 — live dry runs.** See `TEST-PLAN.md`. An ordered sequence of 5
  dry runs actually drives the companion CLI (`./bin/start`, `/recommend-stack`,
  `/try-next`, `/weekly-report`) against real or fixture student folders and
  diffs the companion's output against `tests/fixtures/<id>/expected-stack.md`.

## Where fixtures land

`tests/fixtures/<id>/` (generated, gitignored):
- `profile.md` — a profile in the same format as `students/TEMPLATE/profile.md`
- `expected-stack.json` — `recommend_stack(profile)` as sorted-key JSON
- `expected-stack.md` — a human-readable render for diffing against a live run

## Ambiguity calls made while encoding the rubric

- **Tie-break order:** the rubric doc says pick "the first candidate ranked
  by (tier asc, cost asc, and the slot's natural preference order)". Taken
  literally, cost-ascending would rank the free phone timer ahead of the
  one-time-cost Time Timer at the same tier — but the rubric's own worked
  example (student-a) picks Time Timer. We resolved this by treating cost as
  a **budget-ceiling filter only**, and using the catalog's listed order as
  the tie-break within a tier. This matches every worked example and golden
  fixture (S01, S13).
- **`time-blindness` — RESOLVED as soft-fallback-with-flag.** The property
  layer surfaced a genuine gap: for a time-blindness profile where no visual
  timer is affordable (e.g. `free-only` with `Time Timer` marked ❌ — the only
  affordable visual timer), what should the Timer be? The maintainer chose to
  **never leave a time-blind student without a timer**: prefer a visual timer,
  but when none is in-budget, fall back to a plain timer (`phone timer`) **and**
  emit a flag naming the unmet visual need (suggesting Structured ($) / Tiimo
  ($$)). `rubric_oracle.py` already behaved this way; property 7 and `docs/04`
  were reconciled to match.
- **`blowing-past-timer`** is a soft preference (visual timers are ranked
  first among ties, but a non-visual in-budget pick is still returned rather
  than leaving the slot empty) — per the doc's own wording ("prefer").
- **Empty-slot flags** are generated generically per slot rather than
  hand-authored per scenario, so wording may not exactly match a future
  live companion's phrasing; `test_rubric.py` only asserts on substrings
  (e.g. "blocker", "platform") rather than exact text.
