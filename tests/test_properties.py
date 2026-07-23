#!/usr/bin/env python3
"""OPTIONAL property-based layer over the recommendation-stack oracle.

This is a *bonus* layer on top of the stdlib Layer 1 (test_rubric.py). It uses
Hypothesis to generate thousands of valid profiles across the whole input
space and assert the rubric invariants hold on every one.

It is fully self-contained and degrades gracefully:

  * Preferred run (with Hypothesis, via uv — DO NOT use pip):
        uv run --with hypothesis python tests/test_properties.py

  * Plain run (Hypothesis absent): clean skip, exit 0 — never a failure:
        python3 tests/test_properties.py

No pytest dependency: each @given-decorated property is called directly from
`if __name__ == '__main__':`.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from hypothesis import given, settings, strategies as st
    from hypothesis import HealthCheck
except ImportError:
    print("hypothesis not installed — run: uv run --with hypothesis python tests/test_properties.py")
    sys.exit(0)

from rubric_oracle import (  # noqa: E402
    recommend_stack,
    CATALOG,
    CANONICAL_FAILURE_MODES,
    BUDGET_CEILING,
    COST_RANK,  # noqa: F401 - part of the "budget/cost helpers" import surface
    OPTIONAL_SLOTS,
    ALWAYS_SLOTS,
    DOWNSHIFT_POOLS,
    _ACTIVATES_SLOT,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_ALL_TOOL_NAMES = sorted({t["name"] for slot in CATALOG for t in CATALOG[slot]})
_PLATFORM_UNIVERSE = ["mac", "ios", "windows", "android", "linux"]
_STATUSES = ["✅", "❌", "🔄"]


def _tool_meta(slot, name):
    for t in CATALOG[slot]:
        if t["name"] == name:
            return t
    for t in DOWNSHIFT_POOLS.get(slot, []):  # F4 downshift picks live outside CATALOG[slot]
        if t["name"] == name:
            return t
    return None


def _slot_entry(stack, slot_name):
    for s in stack["slots"]:
        if s["slot"] == slot_name:
            return s
    return None


def _flag_mentions(stack, slot_name):
    needle = slot_name.lower()
    return any(needle in f.lower() for f in stack["flags"])


# ---------------------------------------------------------------------------
# Strategy: valid profiles across the full space
# ---------------------------------------------------------------------------

@st.composite
def profiles(draw):
    failure_modes = draw(
        st.lists(st.sampled_from(CANONICAL_FAILURE_MODES), min_size=1, unique=True)
    )
    budget = draw(st.sampled_from(["free-only", "low", "open"]))
    platforms = set(
        draw(st.lists(st.sampled_from(_PLATFORM_UNIVERSE), min_size=1, unique=True))
    )
    social = draw(st.sampled_from(["low", "ok"]))
    tried = draw(
        st.dictionaries(
            keys=st.sampled_from(_ALL_TOOL_NAMES),
            values=st.sampled_from(_STATUSES),
            max_size=len(_ALL_TOOL_NAMES),
        )
    )
    return {
        "failure_modes": failure_modes,
        "budget": budget,
        "platforms": platforms,
        "social": social,
        "tried": tried,
    }


_SETTINGS = settings(
    max_examples=300,
    suppress_health_check=[HealthCheck.too_slow],
    deadline=None,
)


# ---------------------------------------------------------------------------
# Properties
# ---------------------------------------------------------------------------

@_SETTINGS
@given(profiles())
def prop_no_silent_empty(profile):
    """1. No slot is silently empty: pick is non-None OR a flag names it.
    The 4 Always slots must be filled-or-flagged."""
    stack = recommend_stack(profile)
    for s in stack["slots"]:
        if s["pick"] is None:
            assert _flag_mentions(stack, s["slot"]), (
                f"slot '{s['slot']}' has no pick and no flag naming it; flags={stack['flags']}"
            )
    # Always slots must appear at all, and be filled-or-flagged.
    for slot in ALWAYS_SLOTS:
        s = _slot_entry(stack, slot)
        assert s is not None, f"Always slot '{slot}' missing"
        assert s["pick"] is not None or _flag_mentions(stack, slot), (
            f"Always slot '{slot}' neither filled nor flagged"
        )


@_SETTINGS
@given(profiles())
def prop_budget_ceiling(profile):
    """2. Every non-None pick's cost is within the budget ceiling."""
    stack = recommend_stack(profile)
    ceiling = BUDGET_CEILING[profile["budget"]]
    for s in stack["slots"]:
        if s["pick"] is not None:
            assert s["cost"] in ceiling, (
                f"{s['slot']} pick '{s['pick']}' cost {s['cost']} exceeds budget '{profile['budget']}'"
            )


@_SETTINGS
@given(profiles())
def prop_social_low_no_camera(profile):
    """3. social=='low' => no camera_on pick anywhere."""
    stack = recommend_stack(profile)
    if profile["social"] != "low":
        return
    for s in stack["slots"]:
        if s["pick"] is None:
            continue
        meta = _tool_meta(s["slot"], s["pick"])
        assert not (meta and meta.get("camera_on")), (
            f"social='low' but '{s['pick']}' in {s['slot']} is camera_on=True"
        )


@_SETTINGS
@given(profiles())
def prop_optional_slot_iff_mode(profile):
    """4. An optional slot is present IFF an activating failure mode is present."""
    stack = recommend_stack(profile)
    expected = {
        _ACTIVATES_SLOT[fm]
        for fm in profile["failure_modes"]
        if fm in _ACTIVATES_SLOT
    }
    present = {s["slot"] for s in stack["slots"] if s["slot"] in OPTIONAL_SLOTS}
    assert present == expected, (
        f"optional slots present {present} != activated-by-failure-modes {expected}"
    )


@_SETTINGS
@given(profiles())
def prop_no_rejected_pick(profile):
    """5. No pick is a tool marked '❌' in tried."""
    stack = recommend_stack(profile)
    tried = profile["tried"]
    for s in stack["slots"]:
        if s["pick"] is not None:
            assert tried.get(s["pick"]) != "❌", (
                f"{s['slot']} picked '{s['pick']}' which is marked ❌"
            )


@_SETTINGS
@given(profiles())
def prop_platform_legality(profile):
    """6. No pick's platform tag is violated by the profile's platform set."""
    stack = recommend_stack(profile)
    platforms = profile["platforms"]
    for s in stack["slots"]:
        if s["pick"] is None:
            continue
        meta = _tool_meta(s["slot"], s["pick"])
        if meta is None:
            continue
        p = meta.get("platform", "any")
        if p == "mac-only":
            assert "mac" in platforms, (
                f"{s['slot']} picked mac-only '{s['pick']}' without 'mac' in {sorted(platforms)}"
            )
        elif p == "apple-only":
            assert platforms & {"mac", "ios"}, (
                f"{s['slot']} picked apple-only '{s['pick']}' without mac/ios in {sorted(platforms)}"
            )
        elif p == "windows-only":
            assert "windows" in platforms, (
                f"{s['slot']} picked windows-only '{s['pick']}' without 'windows' in {sorted(platforms)}"
            )
        elif p == "android-only":
            assert "android" in platforms, (
                f"{s['slot']} picked android-only '{s['pick']}' without 'android' in {sorted(platforms)}"
            )
        elif p == "desktop":
            assert platforms & {"mac", "windows"}, (
                f"{s['slot']} picked desktop-only '{s['pick']}' without mac/windows in {sorted(platforms)}"
            )


@_SETTINGS
@given(profiles())
def prop_time_blindness_visual(profile):
    """7. If 'time-blindness' in failure_modes, the Timer pick is visual==True,
    OR — when no affordable visual timer exists — a flag records the unmet
    visual need (soft-fallback-with-flag: never leave the Timer empty). This is
    the canonical semantics chosen for time-blindness; see docs/04."""
    if "time-blindness" not in profile["failure_modes"]:
        return
    stack = recommend_stack(profile)
    timer = _slot_entry(stack, "Timer")
    assert timer is not None, "Timer slot missing"
    meta = _tool_meta("Timer", timer["pick"]) if timer["pick"] is not None else None
    is_visual = bool(meta and meta.get("visual"))
    # Fall-back-and-flag is acceptable: a visual timer wasn't affordable, so a
    # plain timer fills the slot and a flag names the unmet visual need.
    has_visual_flag = any("visual" in f.lower() for f in stack["flags"])
    assert is_visual or has_visual_flag, (
        f"time-blindness: Timer pick '{timer['pick']}' is not visual and no "
        f"visual-timer flag is present; flags={stack['flags']}"
    )


# ---------------------------------------------------------------------------
# Runner (no pytest)
# ---------------------------------------------------------------------------

_PROPERTIES = [
    ("1. no slot silently empty (filled-or-flagged)", prop_no_silent_empty),
    ("2. picks within budget ceiling", prop_budget_ceiling),
    ("3. social=low => no camera_on picks", prop_social_low_no_camera),
    ("4. optional slot present IFF activating failure mode", prop_optional_slot_iff_mode),
    ("5. no ❌-marked pick", prop_no_rejected_pick),
    ("6. platform legality", prop_platform_legality),
    ("7. time-blindness => visual timer (or non-visual + unmet-need flag)", prop_time_blindness_visual),
]


def main():
    print("Property-based layer (Hypothesis, 300 examples/property)\n")
    failures = []
    for name, fn in _PROPERTIES:
        try:
            fn()
            print(f"PASS  {name}")
        except Exception as e:  # noqa: BLE001 - want the falsifying example surfaced
            print(f"FAIL  {name}")
            failures.append((name, e))

    print()
    if failures:
        print(f"{len(failures)} propert{'y' if len(failures) == 1 else 'ies'} FAILED:\n")
        for name, e in failures:
            print(f"--- {name} ---")
            print(f"{type(e).__name__}: {e}")
            print()
        sys.exit(1)

    print(f"All {len(_PROPERTIES)} properties passed.")
    sys.exit(0)


if __name__ == "__main__":
    main()
