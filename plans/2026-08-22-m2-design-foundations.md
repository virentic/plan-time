# M2: Design Foundations — Anchor Domains, Abstract Schema, Constraint Library v0

(roadmap: 2026-08-22-job-family-roadmap.md)

**Status:** READY (anchors ratified 2026-08-22; repo bootstrapped — the
remaining M1 Phase-3 items (CI, web skeleton) do NOT block this
markdown-only milestone)
**Effort:** ~2–3 weeks, paper/markdown only — no code. This milestone is
cheap by design: it is the rule-of-three exercise that prevents the
school-skeleton problem from recurring as a plumber-skeleton problem.

- [ ] Phase 1: Anchor domain selection
- [ ] Phase 2: Rule-of-three constraint matrix
- [ ] Phase 3: Abstract schema + solve-stage mapping + constraint library v0
- [ ] Phase 4: Expressibility reality check (go/kill for the design)

## Goal

Three artifacts, each testable against real instance data before M3 writes
any solver code:
1. `docs/design/anchor-domains.md` — the three anchors, with real-world
   instance sketches.
2. `docs/design/constraint-matrix.md` — every constraint each anchor needs,
   classified.
3. `docs/design/schema-and-library-v0.md` — entity schema, solve stages,
   and the closed constraint-template library.

## Phase 1: Anchor domain selection

Owner accepted the three defaults (2026-08-22): **trades dispatch,
clinic/therapist appointments, tutoring center** — substitution remains
open during this phase if practitioner reachability demands it.
Candidates table kept for reference:

| Candidate | Cadence | Job-shaped fit | Reachability |
|---|---|---|---|
| Trades dispatch (plumbing/HVAC, 3–15 techs) | daily | strong (jobs, skills, travel, time windows) | owner network? |
| Clinic / therapist appointments | daily–weekly | strong (appointments, provider skills, rooms) | ? |
| Tutoring center | weekly | strong (sessions, tutor quals, rooms) — closest to PrepTime | ? |
| Home-care visit scheduling | daily | strong, but adds travel-time coupling | ? |
| Sports-league fixtures | seasonal | moderate; bad cadence | good public data |

Selection criteria, in priority order: (1) owner can reach ≥2 real
practitioners for Phase 4 and later M5; (2) daily/weekly re-solve cadence
(the learning-loop fix is the point of the pivot); (3) expressible without
coverage-style rostering or heavy travel-time optimization in v0.

Deliberate spread: the three anchors should NOT be near-clones — at least
one with venues/equipment, one with mobile resources, one high-volume — so
disagreements between them surface schema decisions now instead of at a
customer.

Acceptance: three anchors chosen and recorded with a one-paragraph
realistic instance sketch each (counts: resources, jobs/day, venues,
horizon).

## Phase 2: Rule-of-three constraint matrix

For each anchor, enumerate entities, hard constraints, soft objectives —
from real-world descriptions (practitioner conversation notes, public
domain descriptions, competitor feature lists), not from what our solver
happens to support.

Classify every row into exactly one of:
- **Core invariant** — appears in ≥2 anchors with identical semantics
  (e.g. resource exclusivity, availability windows, skill match, max load).
- **Template parameter** — same shape, different knobs (e.g. capacity
  limits, gap penalties, preference weights).
- **Vertical quirk** — one anchor only. Quirks get a skin-level home or an
  explicit "not in v0" — they must NOT become core concepts.

Also map each row to the PrepTime encoding it descends from
(`prep-time-web/src/problem.py` constraint or objective) or mark it NEW —
this measures how much of the paid-for CP-SAT expertise transfers and
flags the genuinely novel encodings for M3 attention.

Acceptance: matrix complete for all three anchors; every row classified;
disagreements between anchors resolved with a written decision (the
"where the three disagree, the abstraction needs a decision" rule).

## Phase 3: Abstract schema + solve stages + constraint library v0

- **Entity schema:** `resource`, `job`, `venue`, `skill/tag`,
  `time-grid/horizon`, `assignment pin` — nouns only, no behavior. Explicit
  mapping table: PrepTime teacher/class/room/slot → schema terms, and the
  same for each anchor (this table later drives the chat configurator and
  the UI vocabulary skins).
- **Solve-stage mapping:** confirm the two-stage decomposition transfers —
  Stage 1 assign resources to jobs (descends from `assignment_bridge.py`),
  Stage 2 place jobs on the grid + venue allocation (descends from
  `solver_bridge.py`/`solver.py`), room-fit-style second pass where bound
  proofs demand it. Document where the anchors strain the decomposition
  (e.g. travel time couples Stage 1 and Stage 2 for mobile resources —
  decide: sequential with feedback, or defer mobile coupling to post-v0).
- **Constraint library v0:** one page per template: name, semantics (plain
  English + formal), parameters, CP-SAT encoding sketch (referencing the
  PrepTime encoding it descends from where applicable), which anchors use
  it, known encoding risks (bound-proof stalls, symmetry). The library is
  CLOSED: adding a template is a deliberate design act with this same
  one-page rigor, never a customer-request hotfix.
- **Objective families:** lex-priority tiers (descends from the existing
  lex machinery): coverage/fulfillment > hard preferences > fairness/
  distribution > gaps/waste. Per-anchor default orderings.
- Draft **M5 kill/pivot criteria** while judgment is cold (finalized in
  M5): e.g. "≥N of the practitioners complete a real schedule and
  voluntarily return for a second session within a month" — owner to set N
  and the wording.

Acceptance: all three docs merged; every constraint-matrix core/template
row has a library entry; the meta-language non-goal restated in the
library doc's header.

## Phase 4: Expressibility reality check (go/kill)

For each anchor, obtain 1–2 REAL instances (a practitioner's actual week,
anonymized, or a faithfully realistic reconstruction — not a synthetic
sampler output) and hand-translate them into the v0 schema + library on
paper.

- **Go:** all three anchors express fully, with quirks handled at skin
  level or consciously deferred.
- **Revisit (yellow):** one anchor needs ≤2 new templates → add them via
  the one-page rigor, stay on course.
- **Kill/pivot (red):** any anchor requires meta-language-shaped concepts
  (user-defined relationships, arbitrary cross-entity predicates) to
  express its *core* workflow → the family boundary is wrong; stop and
  re-scope before M3 spends solver effort.

Acceptance: written verdict per anchor appended to
`docs/design/anchor-domains.md`; roadmap M3 unblocked or re-scoped.

## Out of scope

- Any code, including prototype solvers (M3) and UI sketches beyond
  vocabulary tables (M4).
- Rostering/coverage-style scheduling (explicit family non-goal).
- Chat-configurator prompt design (M5; Phase 3's mapping tables are its
  future input).
- Pricing/brand/landing pages.

## Invariants touched

- Plans discipline (`rules/shared.md` §Plans) — this plan produces only
  markdown.
- The roadmap's abstraction doctrine (nouns not semantics; closed library)
  — Phase 3 and 4 are its mechanical enforcement.
