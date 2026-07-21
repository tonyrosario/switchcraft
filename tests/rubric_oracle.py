"""Reference implementation of docs/04-recommendation-stack.md.

Pure standard library. Deterministic — no datetime.now(), no random.

This module is the "oracle": a from-scratch, mechanical re-encoding of the
recommendation rubric, independent of whatever the live `/recommend-stack`
and `/try-next` companion commands do. Layer 1 tests (test_rubric.py) check
that this oracle is internally consistent and matches student-a's committed
stack. Layer 2 (see TEST-PLAN.md) then dry-runs the *live* companion and
diffs its output against this oracle's fixtures.

Fixed "today" constant for anything that would otherwise need datetime.now().
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

FIXED_TODAY = "2026-07-20"  # deterministic stand-in for "now" — never call datetime.now()

COST_RANK = {"FREE": 0, "ONETIME": 1, "S": 2, "SS": 3, "SSS": 4}

BUDGET_CEILING = {
    "free-only": {"FREE", "ONETIME"},
    "low": {"FREE", "ONETIME", "S"},
    "open": {"FREE", "ONETIME", "S", "SS", "SSS"},
}

TIER_RANK = {"T1": 1, "T2": 2, "T3": 3}

ALWAYS_SLOTS = ["Timer", "Switch trigger", "Parking lot", "Companion"]
OPTIONAL_SLOTS = ["Accountability", "Blocker", "Planner", "Ambient"]
SLOT_ORDER = ALWAYS_SLOTS + OPTIONAL_SLOTS

CANONICAL_FAILURE_MODES = [
    "context-switching",
    "task-initiation",
    "isolation",
    "distraction",
    "overwhelm",
    "sensory",
    "long-block-fatigue",
    "time-blindness",
    "blowing-past-timer",
]

# Failure mode -> optional slot it activates (subset of CANONICAL_FAILURE_MODES).
# time-blindness and blowing-past-timer activate no *new* slot; they instead
# constrain/escalate existing Always slots (handled specially below).
_ACTIVATES_SLOT = {
    "context-switching": "Accountability",
    "task-initiation": "Accountability",
    "isolation": "Accountability",
    "distraction": "Blocker",
    "overwhelm": "Planner",
    "sensory": "Ambient",
    "long-block-fatigue": "Ambient",
}

# ---------------------------------------------------------------------------
# Catalog
#
# Each tool dict may include: name, cost, tier, platform ('any' | 'apple-only'
# | 'mac-only'), and slot-specific flags (visual, forced_break, locked,
# camera_on). Missing flags default to False. List order per slot IS the
# slot's natural preference order from docs/04-recommendation-stack.md /
# catalog.md — ties break on this order, not on cost (see AMBIGUITY note in
# tests/README.md: Time Timer is listed/preferred ahead of the free phone
# timer despite costing more, matching the worked example in the rubric doc).
# ---------------------------------------------------------------------------

CATALOG = {
    "Timer": [
        {"name": "Time Timer", "cost": "ONETIME", "tier": "T1", "platform": "any", "visual": True},
        {"name": "phone timer", "cost": "FREE", "tier": "T1", "platform": "any", "visual": False},
        {"name": "Pomofocus", "cost": "FREE", "tier": "T1", "platform": "any", "visual": False},
        {"name": "Focus To-Do", "cost": "S", "tier": "T2", "platform": "any", "visual": False},
        {"name": "Tiimo", "cost": "SS", "tier": "T2", "platform": "any", "visual": True},
        {"name": "Structured", "cost": "S", "tier": "T2", "platform": "any", "visual": True},
    ],
    "Switch trigger": [
        {"name": "recurring phone alarms", "cost": "FREE", "tier": "T1", "platform": "any", "forced_break": False},
        {"name": "calendar alerts", "cost": "FREE", "tier": "T1", "platform": "any", "forced_break": False},
        {"name": "Time Out", "cost": "FREE", "tier": "T1", "platform": "apple-only", "forced_break": True},
        {"name": "Stretchly", "cost": "FREE", "tier": "T1", "platform": "any", "forced_break": True},
        {"name": "Cold Turkey Blocker", "cost": "ONETIME", "tier": "T2", "platform": "mac-only", "forced_break": False, "locked": True},
    ],
    "Parking lot": [
        {"name": "Apple Reminders", "cost": "FREE", "tier": "T1", "platform": "any"},
        {"name": "notebook", "cost": "FREE", "tier": "T1", "platform": "any"},
    ],
    "Companion": [
        {"name": "switchcraft", "cost": "FREE", "tier": "T1", "platform": "any"},
    ],
    "Accountability": [
        {"name": "pet/dog", "cost": "FREE", "tier": "T1", "platform": "any", "camera_on": False},
        {"name": "person to call", "cost": "FREE", "tier": "T1", "platform": "any", "camera_on": False},
        {"name": "Study Together", "cost": "FREE", "tier": "T1", "platform": "any", "camera_on": False},
        {"name": "Focusmate", "cost": "FREE", "tier": "T1", "platform": "any", "camera_on": True},
        {"name": "Flow Club", "cost": "SS", "tier": "T2", "platform": "any", "camera_on": True},
        {"name": "Caveday", "cost": "SSS", "tier": "T3", "platform": "any", "camera_on": True},
    ],
    "Blocker": [
        {"name": "SelfControl", "cost": "FREE", "tier": "T1", "platform": "mac-only"},
        {"name": "macOS Screen Time", "cost": "FREE", "tier": "T1", "platform": "apple-only"},
        {"name": "Freedom", "cost": "SS", "tier": "T2", "platform": "any"},
        {"name": "Opal", "cost": "SSS", "tier": "T3", "platform": "any"},
    ],
    "Planner": [
        {"name": "Goblin Tools", "cost": "FREE", "tier": "T1", "platform": "any"},
        {"name": "calendar", "cost": "FREE", "tier": "T1", "platform": "any"},
        {"name": "Structured", "cost": "S", "tier": "T2", "platform": "any", "visual": True},
        {"name": "TickTick", "cost": "S", "tier": "T2", "platform": "any"},
        {"name": "Sunsama", "cost": "SSS", "tier": "T3", "platform": "any"},
        {"name": "Motion", "cost": "SSS", "tier": "T3", "platform": "any"},
    ],
    "Ambient": [
        {"name": "Noisli", "cost": "FREE", "tier": "T1", "platform": "any"},
        {"name": "lo-fi", "cost": "FREE", "tier": "T1", "platform": "any"},
        {"name": "window light", "cost": "FREE", "tier": "T1", "platform": "any"},
        {"name": "Brain.fm", "cost": "SS", "tier": "T2", "platform": "any"},
        {"name": "Endel", "cost": "SSS", "tier": "T3", "platform": "any"},
    ],
}

_ESCALATED_TRIGGER_NAMES = {"Time Out", "Stretchly"}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _platform_ok(tool, platforms):
    platforms = set(platforms or [])
    p = tool.get("platform", "any")
    if p == "any":
        return True
    if p == "apple-only":
        return bool(platforms & {"mac", "ios"})
    if p == "mac-only":
        return "mac" in platforms
    return True


def _cost_ok(tool, budget):
    return tool["cost"] in BUDGET_CEILING[budget]


def _social_ok(tool, social):
    if social == "low" and tool.get("camera_on", False):
        return False
    return True


def _not_rejected(tool, tried):
    return tried.get(tool["name"]) != "❌"


def _active_optional_slots(failure_modes):
    """Return the set of optional slots activated by this profile's failure modes."""
    active = set()
    for fm in failure_modes:
        slot = _ACTIVATES_SLOT.get(fm)
        if slot:
            active.add(slot)
    return active


def _flags(failure_modes):
    return {
        "time_blindness": "time-blindness" in failure_modes,
        "blowing_past_timer": "blowing-past-timer" in failure_modes,
    }


def _base_candidates(slot, profile):
    tried = profile.get("tried", {}) or {}
    out = []
    for idx, tool in enumerate(CATALOG[slot]):
        if not _platform_ok(tool, profile["platforms"]):
            continue
        if not _cost_ok(tool, profile["budget"]):
            continue
        if not _social_ok(tool, profile.get("social", "ok")):
            continue
        if not _not_rejected(tool, tried):
            continue
        out.append((idx, tool))
    return out


def _rank_key(idx, tool, prefer_visual=False):
    # Ambiguity call (see tests/README.md): ties break on the catalog's
    # natural preference order, NOT on cost. The rubric's own worked example
    # picks Time Timer (ONETIME) over the free phone timer at the same tier,
    # so cost is a budget *filter* only, never a tie-break sort key.
    visual_key = 0 if (prefer_visual and tool.get("visual")) else 1
    return (TIER_RANK[tool["tier"]], visual_key, idx)


def _pick(slot, candidates, prefer_visual=False):
    if not candidates:
        return None
    ranked = sorted(candidates, key=lambda pair: _rank_key(pair[0], pair[1], prefer_visual))
    return ranked[0][1]


def _flag_for_empty_slot(slot, profile):
    budget = profile["budget"]
    platforms = sorted(profile.get("platforms", []))
    suggestion = {
        "Timer": "Time Timer ($, one-time)",
        "Switch trigger": "Stretchly (free, cross-platform)",
        "Parking lot": "Apple Reminders (free)",
        "Companion": "switchcraft (free)",
        "Accountability": "Focusmate free tier",
        "Blocker": "Freedom ($$)",
        "Planner": "Structured ($)",
        "Ambient": "Brain.fm ($$)",
    }.get(slot, "a higher-budget option")
    return (
        f"no in-budget, platform-compatible {slot.lower()} pick for "
        f"platforms={platforms} at budget='{budget}' — consider {suggestion} "
        f"if the budget or platform constraint can move."
    )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def recommend_stack(profile):
    """profile = {failure_modes, budget, platforms, social, tried}"""
    failure_modes = list(profile.get("failure_modes", []))
    flags_in = _flags(failure_modes)
    active_optional = _active_optional_slots(failure_modes)

    slots_in_play = ALWAYS_SLOTS + [s for s in OPTIONAL_SLOTS if s in active_optional]
    held = [s for s in OPTIONAL_SLOTS if s not in active_optional]

    out_slots = []
    flags = []

    for slot in slots_in_play:
        candidates = _base_candidates(slot, profile)
        prefer_visual = False

        if slot == "Timer" and flags_in["time_blindness"]:
            visual_only = [c for c in candidates if c[1].get("visual")]
            if visual_only:
                candidates = visual_only
            else:
                flags.append(
                    f"time-blindness wants a visual Timer but none is in-budget/platform-compatible "
                    f"for platforms={sorted(profile.get('platforms', []))} at budget='{profile['budget']}'."
                )

        if slot == "Timer" and flags_in["blowing_past_timer"]:
            prefer_visual = True

        if slot == "Switch trigger" and flags_in["blowing_past_timer"]:
            escalated = [c for c in candidates if c[1].get("forced_break")]
            if escalated:
                candidates = escalated
            else:
                flags.append(
                    "blowing-past-timer wants a forced-break switch trigger (Time Out / Stretchly) "
                    f"but none is in-budget/platform-compatible for platforms={sorted(profile.get('platforms', []))} "
                    f"at budget='{profile['budget']}'."
                )

        pick = _pick(slot, candidates, prefer_visual=prefer_visual)

        if pick is None:
            flags.append(_flag_for_empty_slot(slot, profile))
            out_slots.append({"slot": slot, "pick": None, "tier": None, "cost": None, "note": "no candidate available"})
            continue

        note_bits = []
        if slot == "Timer" and flags_in["time_blindness"]:
            note_bits.append("visual pick for time-blindness")
        if slot == "Timer" and flags_in["blowing_past_timer"]:
            note_bits.append("visual preferred for blowing-past-timer")
        if slot == "Switch trigger" and flags_in["blowing_past_timer"]:
            note_bits.append("escalated to a forced-break trigger for blowing-past-timer")
        if not note_bits:
            note_bits.append(f"lowest-tier in-budget default for {slot}")
        out_slots.append({
            "slot": slot,
            "pick": pick["name"],
            "tier": pick["tier"],
            "cost": pick["cost"],
            "note": "; ".join(note_bits),
        })

    return {"slots": out_slots, "flags": flags, "held": held}


def try_next(profile, toolkit_tracked=None):
    """Top-5 not-yet-tried tools from slots activated by the profile, ranked by
    (slot priority, tier asc, cost asc / catalog order), excluding any '❌'.
    """
    failure_modes = list(profile.get("failure_modes", []))
    active_optional = _active_optional_slots(failure_modes)
    slots_in_play = ALWAYS_SLOTS + [s for s in OPTIONAL_SLOTS if s in active_optional]

    tried = dict(profile.get("tried", {}) or {})
    if toolkit_tracked:
        tried.update(toolkit_tracked)

    candidates = []
    for slot in slots_in_play:
        for idx, tool in enumerate(CATALOG[slot]):
            status = tried.get(tool["name"])
            if status in ("✅", "❌", "🔄"):
                continue
            if not _platform_ok(tool, profile["platforms"]):
                continue
            if not _cost_ok(tool, profile["budget"]):
                continue
            if not _social_ok(tool, profile.get("social", "ok")):
                continue
            candidates.append((SLOT_ORDER.index(slot), TIER_RANK[tool["tier"]], idx, slot, tool))

    candidates.sort(key=lambda c: (c[0], c[1], c[2]))

    matched_modes = [fm for fm in failure_modes if fm in _ACTIVATES_SLOT] or ["baseline (Always slots)"]
    out = []
    for _, _, _, slot, tool in candidates[:5]:
        why = f"{slot} slot — {tool['tier']} default, activated by {', '.join(matched_modes)}"
        out.append({"tool": tool["name"], "tier": tool["tier"], "why": why})
    return out


def pretty_print_stack(stack):
    lines = ["| Slot | Pick | Tier | Note |", "|---|---|---|---|"]
    for s in stack["slots"]:
        pick = s["pick"] if s["pick"] is not None else "— (none available)"
        tier = s["tier"] or "—"
        lines.append(f"| {s['slot']} | {pick} | {tier} | {s['note']} |")
    if stack["flags"]:
        lines.append("")
        lines.append("Flags:")
        for f in stack["flags"]:
            lines.append(f"- {f}")
    if stack["held"]:
        lines.append("")
        lines.append("Held (not activated): " + ", ".join(stack["held"]))
    return "\n".join(lines)
