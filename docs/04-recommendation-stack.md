# Recommendation Stack — rubric & decision tree

The catalog is a menu. This turns it into a personalized loadout: fixed slots, each filled with one tool matched to the student's profile, starting at the lowest tier that could plausibly work.

## The slots

| Slot | Always? | Turns on when | T1 default | Escalation (T2 → T3) |
|---|---|---|---|---|
| Timer (externalize time) | Always | — | Time Timer or phone timer | Focus To-Do → Tiimo |
| Switch trigger (force the boundary) | Always | — | recurring phone alarms / calendar alerts | Time Out / Stretchly → Cold Turkey (locked mode) |
| Parking lot (offload intrusions) | Always | — | Apple Reminders or notebook | (rarely escalates) |
| Companion (transition ritual + log) | Always | — | switchcraft (this kit) | — |
| Accountability | Optional | task-initiation OR isolation | pet/dog, person to call, or Focusmate (free) | Flow Club → Caveday / live coach |
| Blocker | Optional | distraction / rabbit-holing | SelfControl or macOS Screen Time | Freedom → Opal |
| Planner | Optional | overwhelm / too many tasks | Goblin Tools + a calendar | Structured / TickTick → Sunsama / Motion |
| Ambient | Optional | sensory dysregulation OR long-block fatigue | Noisli / lo-fi / window light | Brain.fm → Endel |

## Decision tree — dominant failure mode → slots to add

**Context-switching / boundary anxiety (leaving one task, starting the next)**
Lean hard on Companion + Parking lot + Switch trigger; pre-name the next block's first action; add a light Accountability pick for re-initiation after the switch.

**Task initiation / can't start**
Add Accountability (Focusmate free → Flow Club) + the first-physical-action ritual.

**Blowing past the timer / hyperfocus**
Escalate the Switch trigger slot — visible Time Timer → forced-break app → hard blocker with locked mode.

**Distraction / rabbit-holing**
Add Blocker (SelfControl free → Freedom) + optionally Ambient masking.

**Time-blindness**
Constrain the Timer to a VISUAL timer/timeline (Time Timer, Tiimo, Structured).
If none is affordable within budget (e.g. `free-only` with Time Timer ruled out),
do **not** leave the Timer empty — fall back to a plain timer and raise a flag
naming the unmet visual need (consider Structured ($) or Tiimo ($$)).

**Overwhelm / task breakdown**
Add Planner (Goblin Tools to break tasks down + a calendar → Structured/Sunsama).

**Sensory dysregulation**
Add Ambient (Noisli → Brain.fm → Endel) + fidget/standing/window light.

## Constraint filters

After picking by failure mode, prune with the student's Constraints (from `profile.md`):

- **Budget ceiling:** if free-only, cap every slot at Free/T1 picks — Time Timer (or a phone timer, free), recurring phone alarms (free), Apple Reminders (free), switchcraft (free with a Claude subscription), pet/person/Focusmate free tier (free), macOS Screen Time or SelfControl (free), Goblin Tools + a free calendar (free), Noisli free tier / lo-fi / window light (free).
- **Platform:** all picks in this catalog work on Mac + iPhone. Flag Apple-only ones (Be Focused, Session, Time Out) and Mac-only ones (SelfControl, Cold Turkey desktop) if the student's platform mix doesn't cover both.
- **Social tolerance:** if low, prefer silent Discord rooms / a pet / a known person over camera-on Focusmate or hosted Flow Club.

## Escalation rule

Fill every needed slot at T1 first. Escalate a slot to T2/T3 only after its current pick is tried and logged ❌ or "not enough." This is what `/try-next` sequences — so `/recommend-stack` builds the loadout, `/try-next` upgrades within it.

## Worked example — student-a

Context-switching (primary) + task-initiation (secondary), default all-T1 budget:

| Slot | Pick | Why |
|---|---|---|
| Timer | Time Timer | Visible, silent countdown — externalizes "how much time is left" without another screen. |
| Switch trigger | Recurring phone alarms | Makes the alarm, not willpower, the authority on switching. |
| Parking lot | Apple Reminders | Already installed, zero-friction capture for intrusions mid-block. |
| Companion | switchcraft | Runs the transition ritual and logs the switch feeling every time. |
| Accountability | Focusmate (free) + the dog | Dog is already present (calming, zero-cost); Focusmate free tier adds structure for re-initiating after a switch. |
| Blocker / Planner / Ambient | not yet filled | No distraction, overwhelm, or sensory leak has shown up yet — add only if a leak appears. |

Run `/recommend-stack <student>` to generate or refresh a stack; it writes into the student's `toolkit.md`.
