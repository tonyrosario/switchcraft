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
    "sensory",          # under-stimulation / dysregulation — wants MASKING or regulating input
    "sensory-overload",  # hypersensitivity (often autistic) — wants LESS input, not more
    "long-block-fatigue",
    "time-blindness",
    "blowing-past-timer",
]

# Failure mode -> optional slot it activates (subset of CANONICAL_FAILURE_MODES).
# time-blindness and blowing-past-timer activate no *new* slot; they instead
# constrain/escalate existing Always slots (handled specially below).
# sensory and sensory-overload both activate Ambient but pull in opposite
# directions — see the direction filter in recommend_stack.
_ACTIVATES_SLOT = {
    "context-switching": "Accountability",
    "task-initiation": "Accountability",
    "isolation": "Accountability",
    "distraction": "Blocker",
    "overwhelm": "Planner",
    "sensory": "Ambient",
    "sensory-overload": "Ambient",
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
        {"name": "Cold Turkey Blocker", "cost": "ONETIME", "tier": "T2", "platform": "desktop", "forced_break": False, "locked": True},
    ],
    "Parking lot": [
        {"name": "Apple Reminders", "cost": "FREE", "tier": "T1", "platform": "apple-only"},
        {"name": "Google Tasks", "cost": "FREE", "tier": "T1", "platform": "any"},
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
        {"name": "Windows Family Safety (App Limits)", "cost": "FREE", "tier": "T1", "platform": "windows-only"},
        {"name": "Android Digital Wellbeing (App Timers)", "cost": "FREE", "tier": "T1", "platform": "android-only"},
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
        # direction: "mask" adds/entrains sound, "regulate" is neutral, "reduce"
        # cuts input. sensory (understim) uses mask/regulate; sensory-overload
        # (hypersensitivity) filters to "reduce". Reduce picks are appended LAST
        # so the default (mask) selection order for `sensory` is unchanged.
        {"name": "Noisli", "cost": "FREE", "tier": "T1", "platform": "any", "direction": "mask"},
        {"name": "lo-fi", "cost": "FREE", "tier": "T1", "platform": "any", "direction": "mask"},
        {"name": "window light", "cost": "FREE", "tier": "T1", "platform": "any", "direction": "regulate"},
        {"name": "Brain.fm", "cost": "SS", "tier": "T2", "platform": "any", "direction": "mask"},
        {"name": "Endel", "cost": "SSS", "tier": "T3", "platform": "any", "direction": "mask"},
        {"name": "quiet / low-sensory space", "cost": "FREE", "tier": "T1", "platform": "any", "direction": "reduce"},
        {"name": "earplugs (e.g. Loop)", "cost": "ONETIME", "tier": "T1", "platform": "any", "direction": "reduce"},
        {"name": "noise-cancelling headphones", "cost": "ONETIME", "tier": "T2", "platform": "any", "direction": "reduce"},
    ],
}

_ESCALATED_TRIGGER_NAMES = {"Time Out", "Stretchly"}

# ---------------------------------------------------------------------------
# Accommodations — the SECOND profile axis.
#
# Failure modes (above) describe what breaks and resolve to a TOOL pick.
# Accommodations describe how the COMPANION should behave and resolve to no
# tool at all — they are read by AGENTS.md / the commands (F4/F6/F7), not by
# the stack builder. The oracle's only job here is to canonicalize the
# vocabulary, validate a profile's values, and echo the resolved set so there
# is a single source of truth the live companion can be diffed against.
# ---------------------------------------------------------------------------

ACCOMMODATIONS = {
    "transitions": {"standard", "needs-warning"},   # F6: pre-announce boundaries, suppress "mix topics?" offer
    "communication": {"standard", "low-text", "voice"},  # F4: shorter prompts, terse/numeric answers, companion writes the log
    "demand-sensitive": {"no", "yes"},              # F6/F4: soften imperatives — offer, don't command (PDA)
    "reassurance": {"standard", "restraint"},       # F7: name reassurance once, don't feed the loop, route to coach
}

ACCOMMODATION_DEFAULTS = {
    "transitions": "standard",
    "communication": "standard",
    "demand-sensitive": "no",
    "reassurance": "standard",
}


def normalize_accommodations(profile):
    """Merge a profile's accommodations over the defaults. Returns
    (resolved_dict, issues_list). Unknown keys or values are dropped and
    reported as human-readable issue strings (surfaced as stack flags)."""
    resolved = dict(ACCOMMODATION_DEFAULTS)
    issues = []
    given = profile.get("accommodations", {}) or {}
    for key, val in given.items():
        if key not in ACCOMMODATIONS:
            issues.append(f"unknown accommodation '{key}' ignored (known: {sorted(ACCOMMODATIONS)})")
            continue
        if val not in ACCOMMODATIONS[key]:
            issues.append(
                f"accommodation '{key}={val}' not recognized; using default "
                f"'{ACCOMMODATION_DEFAULTS[key]}' (allowed: {sorted(ACCOMMODATIONS[key])})"
            )
            continue
        resolved[key] = val
    return resolved, issues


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
    if p == "windows-only":
        return "windows" in platforms
    if p == "android-only":
        return "android" in platforms
    if p == "desktop":  # Windows or Mac (not iOS/Android/Linux) — e.g. Cold Turkey Blocker
        return bool(platforms & {"mac", "windows"})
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
        "sensory_overload": "sensory-overload" in failure_modes,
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


# F4: when an activated optional slot has no in-constraint pick, a weaker but
# on-platform, in-budget tool from this pool partially covers the need.
DOWNSHIFT_POOLS = {
    # No true site-blocker runs on every platform/budget. A forced-break tool is
    # a weaker but on-platform partial defense (it interrupts a rabbit-hole; it
    # does not block sites). Used only when the Blocker slot has no in-constraint
    # pick.
    "Blocker": [
        {"name": "Stretchly", "cost": "FREE", "tier": "T1", "platform": "any", "forced_break": True},
        {"name": "Time Out", "cost": "FREE", "tier": "T1", "platform": "apple-only", "forced_break": True},
    ],
}


def _downshift_pick(slot, profile):
    """A weaker but on-platform, in-budget substitute for an activated optional
    slot with no in-constraint pick (F4). Returns a tool dict or None."""
    tried = profile.get("tried", {}) or {}
    cands = []
    for idx, tool in enumerate(DOWNSHIFT_POOLS.get(slot, [])):
        if not _platform_ok(tool, profile["platforms"]):
            continue
        if not _cost_ok(tool, profile["budget"]):
            continue
        if not _social_ok(tool, profile.get("social", "ok")):
            continue
        if not _not_rejected(tool, tried):
            continue
        cands.append((idx, tool))
    return _pick(slot, cands)


def _stretch_option(slot, profile):
    """The cheapest slot option that WOULD work (platform-compatible, social-ok,
    not rejected) but is over budget. Budget is a FLOOR, so this is only ever an
    opt-in 'stretch' the student/coach may choose — never an automatic pick.
    Returns a tool dict or None."""
    tried = profile.get("tried", {}) or {}
    over = []
    for idx, tool in enumerate(CATALOG[slot]):
        if _cost_ok(tool, profile["budget"]):
            continue  # in budget already — not a stretch
        if not _platform_ok(tool, profile["platforms"]):
            continue
        if not _social_ok(tool, profile.get("social", "ok")):
            continue
        if not _not_rejected(tool, tried):
            continue
        over.append((idx, tool))
    if not over:
        return None
    over.sort(key=lambda pair: (COST_RANK[pair[1]["cost"]], TIER_RANK[pair[1]["tier"]], pair[0]))
    return over[0][1]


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

    # Second axis: resolve the companion-behavior accommodations (no tool picks).
    accommodations, acc_issues = normalize_accommodations(profile)
    flags.extend(acc_issues)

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

        optin_fallback = None
        if slot == "Switch trigger" and flags_in["blowing_past_timer"]:
            escalated = [c for c in candidates if c[1].get("forced_break")]
            if escalated:
                # Recommend the forced-break tool immediately (right fit, still
                # T1/free — a within-tier steer, NOT a tier escalation), but as an
                # OPT-IN: the plain default the student would otherwise get becomes
                # the decline-fallback.
                default_pick = _pick(slot, candidates)
                optin_fallback = default_pick["name"] if default_pick else None
                candidates = escalated
            else:
                flags.append(
                    "blowing-past-timer wants a forced-break switch trigger (Time Out / Stretchly) "
                    f"but none is in-budget/platform-compatible for platforms={sorted(profile.get('platforms', []))} "
                    f"at budget='{profile['budget']}'."
                )

        if slot == "Ambient" and flags_in["sensory_overload"]:
            # Hypersensitivity wants LESS input. Filter to reducing tools, the
            # same way time-blindness filters the Timer to visual-only. If a
            # masking `sensory` mode is also present, reduce still wins (never
            # blast audio at someone overloaded).
            reduce_only = [c for c in candidates if c[1].get("direction") == "reduce"]
            if reduce_only:
                candidates = reduce_only
            else:
                flags.append(
                    "sensory-overload wants a reducing Ambient pick (quiet space / earplugs) "
                    f"but none is in-budget/platform-compatible for platforms={sorted(profile.get('platforms', []))} "
                    f"at budget='{profile['budget']}'."
                )

        pick = _pick(slot, candidates, prefer_visual=prefer_visual)

        if pick is None:
            # F4: activated optional slot with no in-constraint pick.
            downshift = _downshift_pick(slot, profile)
            stretch = _stretch_option(slot, profile)  # opt-in only; budget is a floor
            stretch_name = stretch["name"] if stretch else None
            if downshift is not None:
                if stretch_name:
                    flags.append(
                        f"budget is a floor — {stretch_name} would fully fill {slot} but is over budget; "
                        f"add it only if you choose to stretch."
                    )
                out_slots.append({
                    "slot": slot, "pick": downshift["name"], "tier": downshift["tier"],
                    "cost": downshift["cost"],
                    "note": (f"downshift: no in-budget, on-platform {slot.lower()} exists; "
                             f"{downshift['name']} is a partial on-platform substitute"),
                    "opt_in": False, "fallback": None, "downshift": True, "stretch": stretch_name,
                })
                continue
            if stretch_name:
                flags.append(
                    f"budget is a floor — {stretch_name} would fill {slot} but is over budget; "
                    f"add it only if you choose to stretch. No in-budget, on-platform "
                    f"{slot.lower()} exists."
                )
            else:
                flags.append(_flag_for_empty_slot(slot, profile))
            out_slots.append({"slot": slot, "pick": None, "tier": None, "cost": None,
                              "note": "no candidate available", "opt_in": False,
                              "fallback": None, "downshift": False, "stretch": stretch_name})
            continue

        note_bits = []
        if slot == "Timer" and flags_in["time_blindness"]:
            note_bits.append("visual pick for time-blindness")
        if slot == "Timer" and flags_in["blowing_past_timer"]:
            note_bits.append("visual preferred for blowing-past-timer")
        if slot == "Switch trigger" and flags_in["blowing_past_timer"] and optin_fallback:
            note_bits.append(
                f"forced-break trigger for blowing-past-timer — opt-in day one; "
                f"decline → {optin_fallback}"
            )
        if slot == "Ambient" and flags_in["sensory_overload"]:
            note_bits.append("reducing pick for sensory-overload (less input, not more)")
        if not note_bits:
            note_bits.append(f"lowest-tier in-budget default for {slot}")
        out_slots.append({
            "slot": slot,
            "pick": pick["name"],
            "tier": pick["tier"],
            "cost": pick["cost"],
            "note": "; ".join(note_bits),
            "opt_in": optin_fallback is not None,
            "fallback": optin_fallback,
            "downshift": False,
            "stretch": None,
        })

    return {"slots": out_slots, "flags": flags, "held": held,
            "accommodations": accommodations}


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
    acc = stack.get("accommodations")
    if acc and any(v != ACCOMMODATION_DEFAULTS[k] for k, v in acc.items()):
        active = [f"{k}={v}" for k, v in acc.items() if v != ACCOMMODATION_DEFAULTS[k]]
        lines.append("")
        lines.append("Accommodations (companion behavior): " + ", ".join(active))
    return "\n".join(lines)
