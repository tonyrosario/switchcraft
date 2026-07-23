# Recommendation Stack — rubric & decision tree

The catalog is a menu. This turns it into a personalized loadout: fixed slots, each filled with one tool matched to the student's profile, starting at the lowest tier that could plausibly work.

## The slots

| Slot | Always? | Turns on when | T1 default | Escalation (T2 → T3) |
|---|---|---|---|---|
| Timer (externalize time) | Always | — | Time Timer or phone timer | Focus To-Do → Tiimo |
| Switch trigger (force the boundary) | Always | — | recurring phone alarms / calendar alerts | Time Out / Stretchly → Cold Turkey (locked mode) |
| Parking lot (offload intrusions) | Always | — | Apple Reminders (Apple) · Google Tasks (any other platform) | (rarely escalates) |
| Companion (transition ritual + log) | Always | — | switchcraft (this kit) | — |
| Accountability | Optional | task-initiation OR isolation | pet/dog, person to call, or Focusmate (free) | Flow Club → Caveday / live coach |
| Blocker | Optional | distraction / rabbit-holing | SelfControl or macOS Screen Time (Apple) · Windows Family Safety (Windows) · Android Digital Wellbeing (Android) | Freedom → Opal |
| Planner | Optional | overwhelm / too many tasks | Goblin Tools + a calendar | Structured / TickTick → Sunsama / Motion |
| Ambient | Optional | sensory dysregulation OR long-block fatigue OR **sensory overload** | *dysregulation:* Noisli / lo-fi / window light · *overload:* quiet space / earplugs | Brain.fm → Endel (dysregulation only) |

## Decision tree — dominant failure mode → slots to add

**Context-switching / boundary anxiety (leaving one task, starting the next)**
Lean hard on Companion + Parking lot + Switch trigger; pre-name the next block's first action; add a light Accountability pick for re-initiation after the switch.

**Task initiation / can't start**
Add Accountability (Focusmate free → Flow Club) + the first-physical-action ritual.

**Blowing past the timer / hyperfocus**
This student is flagged precisely because plain alarms *don't* stop them, so
recommend the **forced-break Switch trigger immediately** (Time Out / Stretchly)
— it's the right fit and still free (T1), a within-tier steer, not a tier jump.
But present it as **opt-in on day one**: the student actively chooses to enable
the forced break; if they decline, plain **recurring phone alarms** stand as the
pick and the forced break is the first escalation. Prefer a **visible** Timer
(Time Timer) too. Further escalation path if the forced break proves not enough:
→ hard blocker with locked mode (Cold Turkey).

**Distraction / rabbit-holing**
Add Blocker (SelfControl free → Freedom) + optionally Ambient masking.

**Time-blindness**
Constrain the Timer to a VISUAL timer/timeline (Time Timer, Tiimo, Structured).
If none is affordable within budget (e.g. `free-only` with Time Timer ruled out),
do **not** leave the Timer empty — fall back to a plain timer and raise a flag
naming the unmet visual need (consider Structured ($) or Tiimo ($$)).

**Overwhelm / task breakdown**
Add Planner (Goblin Tools to break tasks down + a calendar → Structured/Sunsama).

**Sensory dysregulation (under-stimulation — wants *more* / masking input)**
Add Ambient in the **masking** direction (Noisli → Brain.fm → Endel) + fidget/standing/window light.

**Sensory overload (hypersensitivity — often autistic — wants *less* input)**
This is the mirror image of dysregulation: adding sound makes it worse. Add
Ambient in the **reducing** direction — quiet / low-sensory space (free), earplugs
(e.g. Loop, one-time), noise-cancelling headphones (one-time). Never recommend a
masking/entraining pick (Noisli, Brain.fm, Endel) for an overload profile. If a
student has *both* dysregulation and overload flagged, **reduce wins** — don't
blast audio at someone already overloaded.

## Constraint filters

After picking by failure mode, prune with the student's Constraints (from `profile.md`):

- **Budget ceiling** — three levels, defined explicitly so "free-only" isn't misread as "$0 only":
  - **free-only** = free tools **and one-time purchases** (e.g. a Time Timer, ~$30 once); it excludes only *recurring subscriptions*. A one-time buy is in-budget here.
  - **low** = free/one-time plus the occasional cheap ($) subscription.
  - **open** = any tier if it's the right tool (still prefer the lowest tier that works).

  Under **free-only**, each slot's pick is its free-or-one-time option, and it **branches by platform** rather than defaulting to Apple's:
  - **Timer / Switch trigger / Companion / Planner / Ambient** are platform-general already — Time Timer (or a phone timer), recurring phone alarms, switchcraft, Goblin Tools + a free calendar, Noisli free tier / lo-fi / window light (dysregulation) or a quiet space / earplugs (overload) — no branching needed.
  - **Parking lot:** Apple Reminders on Mac/iPhone; **Google Tasks** on Windows/Android/Linux (a real digital capture pick, not just a fallback to a notebook).
  - **Blocker** (once distraction/rabbit-holing is active): SelfControl or macOS Screen Time on Mac/iPhone; **Windows Family Safety** (App Limits) on Windows; **Android Digital Wellbeing** (App Timers) on Android. **Linux has no free built-in equivalent** — this is a genuine, flagged gap (see "When a needed slot can't be filled" below), not something to paper over with a fabricated pick.
  - **Accountability:** pet/person/Focusmate free tier — already platform-general.

  Do **not** drop the Time Timer just because it costs a one-time fee — it is in-budget under free-only.
- **Platform:** most picks in this catalog work on Mac + iPhone; a growing set now has a genuine Windows and Android equivalent (see above). Flag Apple-only ones (Be Focused, Session, Time Out) and Mac-only ones (SelfControl) if the student's platform mix doesn't cover them. Cold Turkey Blocker is **desktop** (Windows or Mac, not iOS/Android/Linux) — flag it only for a mobile-only or Linux-only student.
- **Social tolerance:** if low, prefer silent Discord rooms / a pet / a known person over camera-on Focusmate or hosted Flow Club.

## Escalation rule

Fill every needed slot at T1 first. Escalate a slot to a **higher-cost tier**
(T2/T3) only after its current pick is tried and logged ❌ or "not enough." This
is what `/try-next` sequences — so `/recommend-stack` builds the loadout,
`/try-next` upgrades within it.

**Failure-mode steer vs. tier escalation (they don't conflict).** A failure mode
may steer the pick to the *best-fit tool within the lowest affordable tier* — e.g.
blowing-past-timer picking the forced-break Time Out (T1/free) over plain alarms
(also T1). That is **not** a tier escalation and is allowed on day one; the
escalation rule above only gates jumps to a *higher-cost* tier. When such a
within-tier steer lands on a more intrusive tool (a forced break, a lockout),
offer it **opt-in** rather than imposing it.

## When a needed slot can't be filled (budget / platform)

Sometimes an activated optional slot — usually **Blocker** — has no tool that
fits both the budget and the platform. Handle it in this order. Never silently
breach a constraint; never silently drop a real need.

1. **Never recommend a platform-incompatible tool.** A tool that can't run is
   useless (e.g. SelfControl on Windows) — skip it.
2. **Downshift to an on-platform, in-budget tool when possible.** If nothing in
   the slot's own category fits, substitute a weaker but on-platform, in-budget
   tool that partially covers the need — e.g. **Linux** has no free built-in
   Blocker equivalent to Screen Time / Family Safety / Digital Wellbeing, so a
   cross-platform forced-break tool (Stretchly) is a partial distraction
   defense there. Flag it as a downshift so the compromise is visible.
3. **Budget is a floor — never auto-pick over it.** If the only tool that would
   *fully* meet the need is over budget, do **not** make it the pick. Surface it
   as an opt-in **stretch**: name the cheapest over-budget option that would work
   and note it's above budget, to be added only if the student/coach chooses to
   stretch.
4. **If nothing on-platform exists at all,** leave the slot empty and flag the
   gap (include the stretch option if there is one).

Same principle as the opt-in rule above: when the right tool crosses a line the
student drew — intrusiveness *or* cost — surface the trade-off and let them
choose. Impose nothing.

## The second axis — Accommodations (companion behavior, not tools)

Failure modes above resolve to a **tool** in a slot. But much of neurodivergent
support isn't a tool at all — it's *how the companion behaves*. Those live on a
separate **accommodations** axis in `profile.md`. They do **not** fill a slot or
change the stack; the companion (`AGENTS.md` and the commands) reads them to adjust
its own behavior. Recognized values:

| Accommodation | Default | When set | What the companion does |
|---|---|---|---|
| `transitions` | `standard` | `needs-warning` (change-aversion, predictability need) | Pre-announces boundaries ("~5 min left"), never springs an unsignposted prompt, and **suppresses the "want to mix topics?" offer** — guaranteed rigidity is the accommodation. |
| `communication` | `standard` | `low-text` / `voice` (dyslexia, low energy) | Asks fewer, shorter questions; accepts terse/numeric/emoji answers; **writes the log itself** from minimal input instead of demanding written entries; recommends voice-capture tools. |
| `demand-sensitive` | `no` | `yes` (demand avoidance / PDA) | Softens imperatives — offers and invites rather than instructs; frames the ritual as the student's, never a command. |
| `reassurance` | `standard` | `restraint` (anxiety, reassurance-seeking) | Names reassurance **once** and does not re-litigate it; if the same anxiety/pull recurs, stops reassuring and routes to the human coach. Restraint, not treatment — see the guardrails in `AGENTS.md`. |

These are additive to any failure-mode stack: a student can be "context-switching,
free-only" *and* `communication: low-text, transitions: needs-warning`. The stack is
the same; the delivery changes.

> Behavior for each accommodation is implemented in `AGENTS.md` (features F4/F6/F7).
> This section defines the vocabulary and defaults; the oracle
> (`tests/rubric_oracle.py`) validates a profile's values and echoes the resolved
> set so the live companion can be diffed against it.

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
