"""The combination matrix — scenarios exercising docs/04-recommendation-stack.md.

Pure data. No imports beyond the standard library are needed to read this
file; rubric_oracle.py consumes the `profile` dicts and test_rubric.py checks
results against `expect`.
"""

SCENARIOS = [
    {
        "id": "S01",
        "name": "golden — student-a (context-switching + task-initiation, free-only)",
        "profile": {
            "failure_modes": ["context-switching", "task-initiation"],
            "budget": "free-only",
            "platforms": {"mac", "ios"},
            "social": "ok",
            "tried": {},
        },
        "expect": {
            "golden_student_a": True,
            "always_picks": {
                "Timer": "Time Timer",
                "Switch trigger": "recurring phone alarms",
                "Parking lot": "Apple Reminders",
                "Companion": "switchcraft",
            },
            "accountability_pick_in": {"pet/dog", "person to call", "Focusmate"},
            "held": ["Blocker", "Planner", "Ambient"],
        },
    },
    {
        "id": "S02",
        "name": "task-initiation, free-only, social LOW",
        "profile": {
            "failure_modes": ["task-initiation"],
            "budget": "free-only",
            "platforms": {"mac", "ios"},
            "social": "low",
            "tried": {},
        },
        "expect": {"accountability_camera_on": False},
    },
    {
        "id": "S03",
        "name": "blowing-past-timer, low budget",
        "profile": {
            "failure_modes": ["blowing-past-timer"],
            "budget": "low",
            "platforms": {"mac", "ios"},
            "social": "ok",
            "tried": {},
        },
        "expect": {
            "switch_trigger_forced_break": True,
            "timer_visual": True,
            "switch_trigger_opt_in": True,
            "switch_trigger_fallback": "recurring phone alarms",
        },
    },
    {
        "id": "S04",
        "name": "distraction, low budget",
        "profile": {
            "failure_modes": ["distraction"],
            "budget": "low",
            "platforms": {"mac", "ios"},
            "social": "ok",
            "tried": {},
        },
        "expect": {"blocker_pick": "SelfControl"},
    },
    {
        "id": "S05",
        "name": "distraction, low budget, windows-only platform — native Blocker parity (F3)",
        "profile": {
            "failure_modes": ["distraction"],
            "budget": "low",
            "platforms": {"windows"},
            "social": "ok",
            "tried": {},
        },
        "expect": {
            "blocker_pick": "Windows Family Safety (App Limits)",
            "blocker_downshift": False,
            "parking_lot_pick": "Google Tasks",
        },
    },
    {
        "id": "S06",
        "name": "time-blindness, open budget",
        "profile": {
            "failure_modes": ["time-blindness"],
            "budget": "open",
            "platforms": {"mac", "ios"},
            "social": "ok",
            "tried": {},
        },
        "expect": {"timer_visual": True},
    },
    {
        "id": "S07",
        "name": "overwhelm, free-only",
        "profile": {
            "failure_modes": ["overwhelm"],
            "budget": "free-only",
            "platforms": {"mac", "ios"},
            "social": "ok",
            "tried": {},
        },
        "expect": {"planner_pick": "Goblin Tools"},
    },
    {
        "id": "S08",
        "name": "sensory, free-only",
        "profile": {
            "failure_modes": ["sensory"],
            "budget": "free-only",
            "platforms": {"mac", "ios"},
            "social": "ok",
            "tried": {},
        },
        "expect": {"ambient_present": True, "ambient_cost": "FREE"},
    },
    {
        "id": "S09",
        "name": "isolation, low budget, social LOW",
        "profile": {
            "failure_modes": ["isolation"],
            "budget": "low",
            "platforms": {"mac", "ios"},
            "social": "low",
            "tried": {},
        },
        "expect": {"accountability_camera_on": False},
    },
    {
        "id": "S10",
        "name": "context-switching, free-only, Focusmate rejected",
        "profile": {
            "failure_modes": ["context-switching"],
            "budget": "free-only",
            "platforms": {"mac", "ios"},
            "social": "ok",
            "tried": {"Focusmate": "❌"},
        },
        "expect": {"accountability_pick_not": "Focusmate"},
    },
    {
        "id": "S11",
        "name": "blowing-past-timer, free-only, Time Timer rejected",
        "profile": {
            "failure_modes": ["blowing-past-timer"],
            "budget": "free-only",
            "platforms": {"mac", "ios"},
            "social": "ok",
            "tried": {"Time Timer": "❌"},
        },
        "expect": {"timer_pick_not": "Time Timer"},
    },
    {
        "id": "S12",
        "name": "overwhelm + distraction, open budget",
        "profile": {
            "failure_modes": ["overwhelm", "distraction"],
            "budget": "open",
            "platforms": {"mac", "ios"},
            "social": "ok",
            "tried": {},
        },
        "expect": {"planner_present": True, "blocker_present": True},
    },
    {
        "id": "S13",
        "name": "task-initiation, open budget (still picks lowest tier)",
        "profile": {
            "failure_modes": ["task-initiation"],
            "budget": "open",
            "platforms": {"mac", "ios"},
            "social": "ok",
            "tried": {},
        },
        "expect": {"accountability_tier": "T1", "accountability_cost": "FREE", "accountability_pick_not": "Flow Club"},
    },
    {
        "id": "S14",
        "name": "sensory + long-block-fatigue, low budget (Brain.fm excluded)",
        "profile": {
            "failure_modes": ["sensory", "long-block-fatigue"],
            "budget": "low",
            "platforms": {"mac", "ios"},
            "social": "ok",
            "tried": {},
        },
        "expect": {"ambient_present": True, "ambient_cost_not": "SS", "ambient_pick_in": {"Noisli", "lo-fi", "window light"}},
    },
    {
        "id": "S15",
        "name": "sensory-overload (autistic hypersensitivity), free-only — reducing pick, not masking",
        "profile": {
            "failure_modes": ["sensory-overload"],
            "budget": "free-only",
            "platforms": {"mac", "ios"},
            "social": "ok",
            "tried": {},
        },
        "expect": {
            "ambient_present": True,
            "ambient_cost": "FREE",
            "ambient_pick": "quiet / low-sensory space",
            "ambient_direction": "reduce",
        },
    },
    {
        "id": "S16",
        "name": "sensory-overload + sensory together — reduce wins (never blast audio at overload)",
        "profile": {
            "failure_modes": ["sensory", "sensory-overload"],
            "budget": "open",
            "platforms": {"mac", "ios"},
            "social": "ok",
            "tried": {},
        },
        "expect": {"ambient_present": True, "ambient_direction": "reduce"},
    },
    {
        "id": "S17",
        "name": "accommodations axis — recognized flags resolve, unknown one is flagged",
        "profile": {
            "failure_modes": ["context-switching"],
            "budget": "free-only",
            "platforms": {"mac", "ios"},
            "social": "ok",
            "tried": {},
            "accommodations": {
                "transitions": "needs-warning",
                "communication": "low-text",
                "reassurance": "restraint",
                "bogus-key": "whatever",
            },
        },
        "expect": {
            "accommodations": {
                "transitions": "needs-warning",
                "communication": "low-text",
                "reassurance": "restraint",
                "demand-sensitive": "no",
            },
            "flag_mentions": ["bogus-key"],
        },
    },
    {
        "id": "S18",
        "name": "distraction, free-only, android-only platform — native Blocker parity (F3)",
        "profile": {
            "failure_modes": ["distraction"],
            "budget": "free-only",
            "platforms": {"android"},
            "social": "ok",
            "tried": {},
        },
        "expect": {
            "blocker_pick": "Android Digital Wellbeing (App Timers)",
            "blocker_downshift": False,
            "parking_lot_pick": "Google Tasks",
        },
    },
    {
        "id": "S19",
        "name": "distraction, free-only, linux-only platform — no native Blocker exists, honest downshift (F3)",
        "profile": {
            "failure_modes": ["distraction"],
            "budget": "free-only",
            "platforms": {"linux"},
            "social": "ok",
            "tried": {},
        },
        "expect": {
            "blocker_pick": "Stretchly",
            "blocker_downshift": True,
            "flag_mentions": ["budget", "Freedom", "stretch"],
            "parking_lot_pick": "Google Tasks",
        },
    },
]
