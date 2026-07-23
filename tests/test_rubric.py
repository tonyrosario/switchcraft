#!/usr/bin/env python3
"""Layer 1 — automated oracle tests.

Pure stdlib, no args, no deps. For every scenario in scenarios.py, checks:
  1. universal invariants (apply to every scenario), and
  2. that scenario's specific `expect` assertions.

Run: python3 tests/test_rubric.py
Exits 0 only if every scenario passes.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rubric_oracle import (  # noqa: E402
    recommend_stack,
    BUDGET_CEILING,
    ALWAYS_SLOTS,
    OPTIONAL_SLOTS,
    CATALOG,
    DOWNSHIFT_POOLS,
)
from scenarios import SCENARIOS  # noqa: E402


class Failure(AssertionError):
    pass


def _slot_dict(stack, slot_name):
    for s in stack["slots"]:
        if s["slot"] == slot_name:
            return s
    return None


def _tool_meta(slot, name):
    for t in CATALOG[slot]:
        if t["name"] == name:
            return t
    for t in DOWNSHIFT_POOLS.get(slot, []):  # F4 downshift picks live outside CATALOG[slot]
        if t["name"] == name:
            return t
    return None


def check_invariants(scenario, stack):
    """The 8 universal invariants every scenario must satisfy."""
    profile = scenario["profile"]
    notes = []

    # 1. All 4 Always slots present with a non-None pick.
    for slot in ALWAYS_SLOTS:
        s = _slot_dict(stack, slot)
        if s is None:
            raise Failure(f"Always slot '{slot}' missing from stack")
        if s["pick"] is None:
            raise Failure(f"Always slot '{slot}' has no pick")
    notes.append("all 4 Always slots present + filled")

    # 2. Every non-None pick's cost is within the budget ceiling.
    ceiling = BUDGET_CEILING[profile["budget"]]
    for s in stack["slots"]:
        if s["pick"] is not None and s["cost"] not in ceiling:
            raise Failure(f"{s['slot']} pick '{s['pick']}' cost {s['cost']} exceeds budget '{profile['budget']}'")
    notes.append("all picks within budget ceiling")

    # 3. If social == 'low', no camera_on pick anywhere.
    if profile.get("social") == "low":
        for s in stack["slots"]:
            if s["pick"] is None:
                continue
            meta = _tool_meta(s["slot"], s["pick"])
            if meta and meta.get("camera_on"):
                raise Failure(f"social='low' but pick '{s['pick']}' is camera_on=True")
    notes.append("social='low' => no camera_on picks")

    # 4. An optional slot is present IFF its activating failure mode is present.
    from rubric_oracle import _ACTIVATES_SLOT  # internal, fine for a white-box test

    active_expected = set()
    for fm in profile["failure_modes"]:
        slot = _ACTIVATES_SLOT.get(fm)
        if slot:
            active_expected.add(slot)
    present_optional = {s["slot"] for s in stack["slots"] if s["slot"] in OPTIONAL_SLOTS}
    if present_optional != active_expected:
        raise Failure(f"optional slots present {present_optional} != expected {active_expected}")
    if set(stack["held"]) != (set(OPTIONAL_SLOTS) - active_expected):
        raise Failure(f"held list {stack['held']} inconsistent with active slots {active_expected}")
    notes.append("optional slot activation matches failure modes; held list consistent")

    # 5. No pick is a tool marked '❌'.
    tried = profile.get("tried", {}) or {}
    for s in stack["slots"]:
        if s["pick"] is not None and tried.get(s["pick"]) == "❌":
            raise Failure(f"{s['slot']} picked '{s['pick']}' which is marked ❌")
    notes.append("no ❌ tool picked")

    # 6. Platform legality: a pick's platform tag must be satisfied by the profile.
    platforms = set(profile["platforms"])
    for s in stack["slots"]:
        if s["pick"] is None:
            continue
        meta = _tool_meta(s["slot"], s["pick"])
        if meta is None:
            continue
        p = meta.get("platform", "any")
        if p == "mac-only" and "mac" not in platforms:
            raise Failure(f"{s['slot']} picked mac-only '{s['pick']}' without 'mac' in platforms")
        if p == "apple-only" and not (platforms & {"mac", "ios"}):
            raise Failure(f"{s['slot']} picked apple-only '{s['pick']}' without mac/ios in platforms")
        if p == "windows-only" and "windows" not in platforms:
            raise Failure(f"{s['slot']} picked windows-only '{s['pick']}' without 'windows' in platforms")
        if p == "android-only" and "android" not in platforms:
            raise Failure(f"{s['slot']} picked android-only '{s['pick']}' without 'android' in platforms")
        if p == "desktop" and not (platforms & {"mac", "windows"}):
            raise Failure(f"{s['slot']} picked desktop-only '{s['pick']}' without mac/windows in platforms")
    notes.append("platform legality respected")

    # 7. Every flag (empty-slot case) has a non-empty human-readable string.
    for flag in stack["flags"]:
        if not isinstance(flag, str) or not flag.strip():
            raise Failure("empty or non-string flag present")
    notes.append("flags well-formed")

    # 8. slots list length == 4 + number of active optional slots (no dupes/extras).
    expected_len = len(ALWAYS_SLOTS) + len(active_expected)
    if len(stack["slots"]) != expected_len:
        raise Failure(f"slots length {len(stack['slots'])} != expected {expected_len}")
    notes.append("slot count matches Always + active-optional")

    return notes


def check_expectations(scenario, stack):
    expect = scenario.get("expect", {})
    notes = []

    def slot(name):
        return _slot_dict(stack, name)

    if expect.get("golden_student_a"):
        for slot_name, tool in expect["always_picks"].items():
            got = slot(slot_name)["pick"]
            if got != tool:
                raise Failure(f"golden student-a: {slot_name} expected '{tool}', got '{got}'")
        acc = slot("Accountability")["pick"]
        if acc not in expect["accountability_pick_in"]:
            raise Failure(f"golden student-a: Accountability pick '{acc}' not in {expect['accountability_pick_in']}")
        if stack["held"] != expect["held"]:
            raise Failure(f"golden student-a: held {stack['held']} != expected {expect['held']}")
        notes.append("matches student-a's committed toolkit.md stack")

    if "accountability_camera_on" in expect:
        meta = _tool_meta("Accountability", slot("Accountability")["pick"])
        if meta.get("camera_on") != expect["accountability_camera_on"]:
            raise Failure("accountability camera_on mismatch")
        notes.append(f"Accountability camera_on == {expect['accountability_camera_on']}")

    if "switch_trigger_forced_break" in expect:
        meta = _tool_meta("Switch trigger", slot("Switch trigger")["pick"])
        if meta.get("forced_break", False) != expect["switch_trigger_forced_break"]:
            raise Failure("switch trigger forced_break mismatch")
        notes.append("Switch trigger forced_break as expected")

    if "switch_trigger_opt_in" in expect:
        st = slot("Switch trigger")
        if st.get("opt_in", False) != expect["switch_trigger_opt_in"]:
            raise Failure(f"switch trigger opt_in expected {expect['switch_trigger_opt_in']}, got {st.get('opt_in')}")
        notes.append("Switch trigger opt-in as expected")

    if "switch_trigger_fallback" in expect:
        st = slot("Switch trigger")
        if st.get("fallback") != expect["switch_trigger_fallback"]:
            raise Failure(f"switch trigger fallback expected '{expect['switch_trigger_fallback']}', got '{st.get('fallback')}'")
        notes.append("Switch trigger decline-fallback as expected")

    if "timer_visual" in expect:
        meta = _tool_meta("Timer", slot("Timer")["pick"])
        if meta.get("visual", False) != expect["timer_visual"]:
            raise Failure("timer visual mismatch")
        notes.append("Timer visual as expected")

    if "blocker_pick" in expect:
        got = slot("Blocker")["pick"] if slot("Blocker") else None
        if got != expect["blocker_pick"]:
            raise Failure(f"blocker pick expected {expect['blocker_pick']}, got {got}")
        notes.append("Blocker pick as expected")

    if "parking_lot_pick" in expect:
        got = slot("Parking lot")["pick"]
        if got != expect["parking_lot_pick"]:
            raise Failure(f"parking lot pick expected {expect['parking_lot_pick']}, got {got}")
        notes.append("Parking lot pick as expected")

    if "blocker_downshift" in expect:
        b = slot("Blocker")
        if (b.get("downshift", False) if b else None) != expect["blocker_downshift"]:
            raise Failure(f"blocker downshift expected {expect['blocker_downshift']}, got {b.get('downshift') if b else None}")
        notes.append("Blocker downshift as expected")

    if "flag_mentions" in expect:
        joined = " ".join(stack["flags"]).lower()
        for term in expect["flag_mentions"]:
            if term.lower() not in joined:
                raise Failure(f"expected a flag mentioning '{term}'; flags={stack['flags']}")
        notes.append("flag mentions expected terms")

    if "planner_pick" in expect:
        got = slot("Planner")["pick"]
        if got != expect["planner_pick"]:
            raise Failure(f"planner pick expected {expect['planner_pick']}, got {got}")
        notes.append("Planner pick as expected")

    if expect.get("ambient_present"):
        s = slot("Ambient")
        if s is None or s["pick"] is None:
            raise Failure("expected Ambient slot present with a pick")
        if "ambient_cost" in expect and s["cost"] != expect["ambient_cost"]:
            raise Failure(f"ambient cost expected {expect['ambient_cost']}, got {s['cost']}")
        notes.append("Ambient present as expected")

    if "accountability_pick_not" in expect:
        got = slot("Accountability")["pick"]
        if got == expect["accountability_pick_not"]:
            raise Failure(f"expected Accountability pick != {expect['accountability_pick_not']}, got {got}")
        notes.append("Accountability pick avoids excluded tool")

    if "timer_pick_not" in expect:
        got = slot("Timer")["pick"]
        if got == expect["timer_pick_not"]:
            raise Failure(f"expected Timer pick != {expect['timer_pick_not']}, got {got}")
        notes.append("Timer pick avoids ❌ tool")

    if expect.get("planner_present"):
        if slot("Planner") is None or slot("Planner")["pick"] is None:
            raise Failure("expected Planner present")
        notes.append("Planner present")

    if expect.get("blocker_present"):
        if slot("Blocker") is None or slot("Blocker")["pick"] is None:
            raise Failure("expected Blocker present")
        notes.append("Blocker present")

    if "accountability_tier" in expect:
        s = slot("Accountability")
        if s["tier"] != expect["accountability_tier"]:
            raise Failure(f"accountability tier expected {expect['accountability_tier']}, got {s['tier']}")
        if "accountability_cost" in expect and s["cost"] != expect["accountability_cost"]:
            raise Failure(f"accountability cost expected {expect['accountability_cost']}, got {s['cost']}")
        notes.append("Accountability stays lowest-tier even at open budget")

    if "ambient_pick" in expect:
        s = slot("Ambient")
        got = s["pick"] if s else None
        if got != expect["ambient_pick"]:
            raise Failure(f"ambient pick expected {expect['ambient_pick']}, got {got}")
        notes.append("Ambient pick as expected")

    if "ambient_direction" in expect:
        s = slot("Ambient")
        meta = _tool_meta("Ambient", s["pick"]) if s and s["pick"] else None
        got = meta.get("direction") if meta else None
        if got != expect["ambient_direction"]:
            raise Failure(f"ambient direction expected {expect['ambient_direction']}, got {got}")
        notes.append(f"Ambient direction == {expect['ambient_direction']}")

    if "accommodations" in expect:
        got = stack.get("accommodations", {})
        for key, val in expect["accommodations"].items():
            if got.get(key) != val:
                raise Failure(f"accommodation {key} expected '{val}', got '{got.get(key)}'")
        notes.append("accommodations resolved as expected")

    if "ambient_cost_not" in expect:
        s = slot("Ambient")
        if s["cost"] == expect["ambient_cost_not"]:
            raise Failure(f"ambient cost should not be {expect['ambient_cost_not']}")
        if "ambient_pick_in" in expect and s["pick"] not in expect["ambient_pick_in"]:
            raise Failure(f"ambient pick '{s['pick']}' not in {expect['ambient_pick_in']}")
        notes.append("Ambient excludes Brain.fm at 'low' budget")

    return notes


def main():
    results = []
    all_ok = True
    for scenario in SCENARIOS:
        sid = scenario["id"]
        try:
            stack = recommend_stack(scenario["profile"])
            inv_notes = check_invariants(scenario, stack)
            exp_notes = check_expectations(scenario, stack)
            results.append((sid, True, "; ".join(inv_notes[-1:] + exp_notes) or "ok"))
        except Failure as e:
            all_ok = False
            results.append((sid, False, str(e)))
        except Exception as e:  # noqa: BLE001 - want failures surfaced, not crashes
            all_ok = False
            results.append((sid, False, f"unexpected error: {e!r}"))

    print(f"{'ID':<5}{'RESULT':<8}NOTE")
    print("-" * 70)
    for sid, ok, note in results:
        print(f"{sid:<5}{'PASS' if ok else 'FAIL':<8}{note}")

    passed = sum(1 for _, ok, _ in results if ok)
    print("-" * 70)
    print(f"{passed}/{len(results)} scenarios passed")

    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
