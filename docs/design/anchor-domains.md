# Anchor Domains

**Milestone:** M2 Phase 1 (`plans/2026-08-22-m2-design-foundations.md`)
**Status:** anchors ratified 2026-08-22; Phase 4 verdicts appended at the bottom.

Three concrete use cases against which the abstract schema and the closed
constraint-template library are designed *simultaneously*. Their purpose is
adversarial: where the three disagree, the abstraction owes a decision
(`rules/shared.md` §Product doctrine). They are not a market plan.

## Selection

Owner accepted the roadmap defaults (2026-08-22) and Phase 1 confirms them
against the plan's three criteria:

| Anchor | Re-solve cadence | Family fit | Excluded v0 machinery |
|---|---|---|---|
| A. Trades dispatch | many times per day | jobs + qualified mobile resource + customer time window | no coverage rostering; travel time is *feasibility-checked*, not optimized |
| B. Clinic / therapist appointments | daily, plus every booking | appointments + qualified practitioner + treatment room | no coverage rostering; no revenue-max yield management |
| C. Tutoring center | weekly (term template) | sessions + qualified tutor + room, group capacity | no coverage rostering; no student-progress optimization |

**Deliberate spread** (the plan's anti-clone requirement):

- **A is mobile** — no venue entity at all; the *place* is the customer's
  address, and the binding structural feature is travel time between
  consecutive jobs of the same resource.
- **B is venue- and equipment-bound** — treatment rooms are scarce and
  typed; some jobs require specific equipment (reformers) rather than a room.
- **C is high-volume and group-shaped** — one resource serves up to 4
  demand-side participants at once, and the participants themselves have
  availability windows.

The spread is what makes the exercise informative. A/B/C disagree on the two
questions that would otherwise be decided by accident: **is the demand-side
party (customer/patient/student) an entity with its own calendar, or an
attribute of the job?** and **is place a scarce resource, or a travel cost?**
Phase 2 records those decisions.

Substitution was left open during Phase 1. **No substitution was made.** The
roadmap's original escape hatch was practitioner reachability, which
`rules/shared.md` §R&D Mode has since removed as a criterion entirely — so the
decision rests on schema spread alone, and the three defaults maximize it. The
nearest rejected candidate, home-care visits, was dropped precisely because it
is close to a clone of Anchor A (mobile resources, travel coupling) and would
have bought a fourth anchor's cost with almost no new design pressure.

## Anchor A — Trades dispatch (residential plumbing + HVAC service)

A 7-person owner-operated service company in a metro area. The dispatcher
(usually the owner's partner) rebuilds the day's board each morning and
patches it repeatedly as the day degrades.

**Realistic instance — one working day**

- **Resources:** 7 field technicians. 5 are generalists; 1 holds the gas
  licence (mandatory for anything touching a gas appliance); 1 is a
  second-year apprentice who may not work unaccompanied on any job requiring
  a licence. Shift windows differ: five run 07:00–15:30, one 10:00–18:30 to
  cover after-work appointments, the apprentice 07:00–15:00.
- **Jobs:** 22 on the board at 06:30. Mix: 9 routine service calls (45–90
  min), 6 installs/replacements (2.5–4 h), 4 quotes (30 min), 3 warranty
  callbacks (60 min). Roughly 4–7 emergency jobs are inserted during the day
  and must be absorbed without cancelling the committed windows.
- **Venues:** none. 22 distinct customer addresses spread over ~35 km;
  door-to-door drive times of 12–45 min, with a 25 min average.
- **Shared equipment:** 1 drain camera rig, 1 jetter trailer, 2 sets of
  gauges. Equipment is mobile and exclusive — two jobs needing the camera
  cannot overlap regardless of which technicians run them.
- **Time grid / horizon:** the working day, 15-minute granularity
  (07:00–19:00 = 48 slots). Job durations are multiples of 15 min but are
  genuinely variable, so the grid must support variable-length jobs, not a
  uniform period.
- **Commitments:** every job carries a promised window — "AM" (08:00–12:00),
  "PM" (12:00–17:00), or a hard appointment (customer taking time off work).
  Breaking a committed window is the failure mode the dispatcher cares about
  most.

**Why it is in the family:** each job needs a time, a qualified resource, and
optionally exclusive equipment. Nothing here is a shift-coverage problem.

**Where it strains the design:** travel time couples the assignment decision
(which tech) to the placement decision (what time) — the two-stage
decomposition inherited from PrepTime assumes those are separable. This is
the single largest known risk in M2 and is decided in
`schema-and-library-v0.md` §Solve stages.

## Anchor B — Clinic / therapist appointments (multi-disciplinary physio)

An allied-health clinic: physiotherapy, remedial massage, and clinical
Pilates under one roof. Front desk books continuously; the schedule is
rebuilt each evening for the next day and patched on every booking or
cancellation.

**Realistic instance — one week**

- **Resources:** 9 practitioners — 5 physiotherapists (2 with dry-needling
  certification, 1 with a women's-health scope, 1 vestibular), 3 remedial
  massage therapists, 1 clinical Pilates instructor. Each has a fixed roster
  of working sessions (e.g. Mon/Wed/Fri 07:00–15:00; Tue/Thu 12:00–20:00) —
  availability is an input, never a decision.
- **Jobs:** 62–78 appointments per day, ~340/week. Durations 30 min
  (standard follow-up), 45 min (initial consult, massage), 60 min (extended
  or Pilates class). Each appointment names a patient and a discipline;
  ~70% also name a required practitioner because the patient is mid-episode.
- **Venues:** 7 treatment rooms. 2 have plinths suited to massage and
  dimmable lighting; 1 is ground-floor accessible (required for a handful of
  post-surgical patients); 4 are general. Plus an open gym floor with 3
  Pilates reformers — Pilates classes consume the gym floor and up to 3
  reformers, not a room.
- **Time grid / horizon:** one week, 15-minute granularity, 07:00–20:00.
  Re-solve latency matters: the front desk expects a new board in seconds.
- **Turnaround:** 5–10 min cleanup between appointments in the same room;
  practitioners need a 30 min break inside any 5-hour stretch.
- **Continuity of care:** a patient in a treatment episode should see the
  same practitioner across appointments. Clinically preferred, commercially
  near-mandatory, but not absolute — a locum is acceptable over cancelling.

**Why it is in the family:** appointments need a time, a qualified
practitioner, and a typed room or equipment. Not coverage rostering — the
roster is an input.

**Where it strains the design:** continuity of care is a constraint *between
jobs* on the identity of the assigned resource, mediated by a demand-side
entity (the patient). PrepTime has no equivalent — its nearest relative is
the cohort-conflict constraint, which is about time, not identity.

## Anchor C — Tutoring center (after-school academic center)

A single-site center running small-group and 1:1 tuition. A term timetable is
built once per term and re-solved weekly as enrolments, tutor availability,
and student sport commitments change.

**Realistic instance — one week of a term**

- **Resources:** 14 tutors, mostly university students working 4–12 h/week.
  Qualification is subject × level (e.g. "Extension 2 Maths", "Year 9
  Science"); 3 senior tutors cover the top levels. Availability is narrow and
  volatile — each tutor supplies a weekly availability grid that changes at
  term boundaries and occasionally mid-term.
- **Jobs:** ~230 sessions per week. Each enrolled student holds a package —
  typically 2 maths sessions + 1 English session per week. Sessions are 60 or
  90 min. About 30 sessions are 1:1; the rest are groups of 2–4 students at
  the same level, and the *grouping is itself a decision* the center is happy
  to have made for it.
- **Demand-side participants:** ~150 students, each with an availability grid
  (school ends 15:20; sport on given afternoons; sibling constraints).
- **Venues:** 6 classrooms (capacity 4, 4, 4, 6, 6, 8) plus an open hall with
  4 tables usable as 4 informal group spaces. Peak demand Mon–Thu
  16:00–20:00 and Sat 09:00–14:00 — the rooms are the binding constraint at
  peak, tutors off-peak.
- **Time grid / horizon:** one week, 30-minute granularity, recurring
  weekly for the term.
- **Preferences:** student–tutor continuity across the term; siblings
  scheduled in the same or adjacent blocks so a parent makes one trip;
  tutors prefer contiguous shifts (a student tutor will not travel in for a
  single isolated hour).

**Why it is in the family:** sessions need a time, a qualified tutor, and a
room with enough capacity. Closest of the three to PrepTime, which is
deliberate — it is the anchor that tells us how much of the paid-for CP-SAT
work transfers directly.

**Where it strains the design:** the demand side is a first-class calendar
(students have availability and cannot be double-booked) *and* group
composition is a decision variable. PrepTime's class rosters are fixed
inputs; here the roster is chosen. This is the second major schema stressor.

## Known limitation: reconstructed, not practitioner-supplied (accepted)

Per `rules/shared.md` §R&D Mode (owner-ratified 2026-08-22): this project
is speculative R&D with **no practitioner contacts and no requirement to
obtain any**. All anchor instances are faithful reconstructions from
public domain knowledge, and that is the intended methodology, not a
shortfall to be remediated:

- Verdicts below are marked as resting on reconstructions.
- If real-world contacts or data ever materialize, they *upgrade* these
  checks opportunistically — they are never a gate on M3, M4, or M5, and
  no agent should ask the owner to supply them.
- The residual risk (a domain constraint nobody thought of) is mitigated
  structurally: the constraint library is extensible under its one-page
  rigor, so a late-discovered constraint is a bounded design task, not a
  schema rewrite.

---

## Phase 4 — Expressibility verdicts

See `expressibility-check.md` for the full hand-translations. Verdicts:

- **Anchor A (trades dispatch): GO, with one deferral.** Every entity and
  hard constraint of the reconstructed day expresses in the v0 schema and
  library. Travel time expresses as a hard sequencing constraint via
  `travel_feasibility`; *optimizing* total drive time is deliberately out of
  v0 (feasibility only). No new template was needed beyond those written in
  Phase 3.
- **Anchor B (clinic): GO.** Expresses fully. Continuity of care uses
  `resource_continuity`; turnaround uses `changeover_buffer`; the reformer
  requirement uses `equipment_exclusivity` with a count. The one quirk —
  Pilates classes consuming the gym floor plus N reformers — is a
  parameterization of the capacity template, not a new concept.
- **Anchor C (tutoring center): YELLOW → resolved to GO.** The first pass
  failed: group composition (which students share a session) is a decision,
  and no v0 template could express it. Rather than admit a meta-language
  shaped concept, Phase 3 added **one** template — `group_formation` — under
  the library's one-page rigor, plus `participant_exclusivity` for the
  student calendar. That is within the plan's yellow band (≤2 new templates)
  and the band's remedy was applied, so the verdict resolves to GO.
- **Family boundary: intact.** No anchor required user-defined
  relationships or arbitrary cross-entity predicates to express its core
  workflow. The red criterion was not triggered. M3 is unblocked.

**Verdict caveat:** all three verdicts rest on reconstructed instances
(see §Known limitation — accepted methodology under §R&D Mode). They prove
the schema is *internally* adequate and that the family boundary holds
against a realistic reading of each domain; a missing real-world
constraint remains possible and is absorbed by the library's extension
rigor if it surfaces. The verdicts are sufficient to proceed with M3 —
and with M4 when the roadmap gets there.
