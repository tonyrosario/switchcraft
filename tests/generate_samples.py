#!/usr/bin/env python3
"""Generate fixtures for every scenario in scenarios.py.

Writes, per scenario, into tests/fixtures/<id>/:
  - profile.md           (same format as students/TEMPLATE/profile.md)
  - expected-stack.json  (json.dumps(recommend_stack(profile), sort_keys=True))
  - expected-stack.md    (human-readable render, for Layer 2 dry-run diffing)

Pure stdlib. Deterministic — uses rubric_oracle.FIXED_TODAY instead of
datetime.now() anywhere a date would otherwise be needed.

Run: python3 tests/generate_samples.py
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rubric_oracle import recommend_stack, pretty_print_stack, FIXED_TODAY  # noqa: E402
from scenarios import SCENARIOS  # noqa: E402

FIXTURES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")

_FM_LABELS = {
    "context-switching": "Freezing at the boundary / context-switching",
    "task-initiation": "Task initiation",
    "isolation": "Isolation (working alone, no body double)",
    "distraction": "Distraction / rabbit-holing",
    "overwhelm": "Overwhelm / task breakdown",
    "sensory": "Sensory dysregulation",
    "long-block-fatigue": "Long-block fatigue (attention drops before the block ends)",
    "time-blindness": "Time-blindness",
    "blowing-past-timer": "Blowing past the timer / hyperfocus",
}

_PLATFORM_LABELS = {"mac": "Mac", "ios": "iPhone", "windows": "Windows", "android": "Android", "linux": "Linux"}

_SOCIAL_LABELS = {
    "ok": "ok with camera-on (Focusmate / Flow Club) if it helps",
    "low": "low — prefer silent presence (pet, person, or a silent room) over camera-on",
}

_BUDGET_LABELS = {
    "free-only": "free-only — free AND one-time purchases (e.g. a Time Timer), but no recurring subscriptions",
    "low": "low — free/one-time plus the occasional cheap ($) subscription",
    "open": "open — any tier if it's the right tool",
}


def _tried_lines(tried):
    if not tried:
        return "- None yet — nothing tried."
    lines = []
    for tool, status in sorted(tried.items()):
        label = {"✅": "worked", "❌": "didn't work", "🔄": "trying now"}.get(status, status)
        lines.append(f"- {tool}: {status} ({label})")
    return "\n".join(lines)


def render_profile_md(scenario):
    p = scenario["profile"]
    fm_lines = "\n".join(f"- {_FM_LABELS.get(fm, fm)}" for fm in p["failure_modes"])
    platforms = ", ".join(_PLATFORM_LABELS.get(pl, pl) for pl in sorted(p["platforms"]))
    social = _SOCIAL_LABELS.get(p["social"], p["social"])
    budget = _BUDGET_LABELS.get(p["budget"], p["budget"])

    return f"""# Student Profile — {scenario['id']} ({scenario['name']})

## Snapshot

- Name: {scenario['id']} fixture student
- Pronouns: they/them
- Working toward: fixture/test scenario for the recommendation-stack rubric
- Working hours: 9:00-18:00 M-F (fixture default; generated {FIXED_TODAY})

## Known failure modes

{fm_lines}

## What helps

- Generated fixture — see docs/04-recommendation-stack.md for the rubric this exercises.
- Tried so far:
{_tried_lines(p["tried"])}

## Timer style

Single-block timer to start (fixture default).

## Constraints

Inputs for `/recommend-stack` — see `docs/04-recommendation-stack.md`.

- Budget ceiling: {budget}
- Platforms: {platforms}
- Social tolerance for body-doubling: {social}

## Schedule variant

Uses the default week. Fixture — no schedule modifications.

## Environment

- Window/light: n/a (fixture)
- Music preference: n/a (fixture)
- Snacks/drinks: n/a (fixture)
- Notebook: n/a (fixture)
"""


def main():
    os.makedirs(FIXTURES_DIR, exist_ok=True)
    summary = []
    for scenario in SCENARIOS:
        sid = scenario["id"]
        out_dir = os.path.join(FIXTURES_DIR, sid)
        os.makedirs(out_dir, exist_ok=True)

        profile = scenario["profile"]
        stack = recommend_stack(profile)

        profile_md_path = os.path.join(out_dir, "profile.md")
        with open(profile_md_path, "w") as f:
            f.write(render_profile_md(scenario))

        json_path = os.path.join(out_dir, "expected-stack.json")
        with open(json_path, "w") as f:
            json.dump(stack, f, sort_keys=True, indent=2)
            f.write("\n")

        md_path = os.path.join(out_dir, "expected-stack.md")
        with open(md_path, "w") as f:
            f.write(f"# Expected stack — {sid}: {scenario['name']}\n\n")
            f.write(pretty_print_stack(stack))
            f.write("\n")

        picks = ", ".join(f"{s['slot']}={s['pick']}" for s in stack["slots"])
        summary.append(f"{sid}: {picks} | flags={len(stack['flags'])} held={stack['held']}")

    for line in summary:
        print(line)
    print(f"\nGenerated {len(SCENARIOS)} fixtures under {FIXTURES_DIR}")


if __name__ == "__main__":
    main()
