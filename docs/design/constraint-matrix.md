# Constraint Matrix — Rule of Three

**Milestone:** M2 Phase 2 (`plans/2026-08-22-m2-design-foundations.md`)
**Anchors:** A = trades dispatch, B = clinic appointments, C = tutoring center
(`anchor-domains.md`)

Every constraint each anchor needs, enumerated from how the domains actually
work — not from what a CP-SAT model conveniently supports. Each row is
classified into exactly one of:

- **CORE** — appears in ≥2 anchors with *identical* semantics.
- **TEMPLATE** — same shape across anchors, different knobs.
- **QUIRK** — one anchor only. Gets a skin-level home, a template of its own
  under the library's one-page rigor, or an explicit "not in v0". A quirk may
  never become a core concept.

**Provenance column** maps each row to the PrepTime encoding it descends
from, at `prep-time-web@1b5b4cba`. `NEW` means no ancestor exists and M3 must
design the encoding from scratch — those rows are where the transferred
CP-SAT expertise runs out and are flagged for M3 attention.

## Entities per anchor

| Concept | A (dispatch) | B (clinic) | C (tutoring) |
|---|---|---|---|
| Resource | technician | practitioner | tutor |
| Job | service call / install / quote | appointment | session |
| Venue | — (none) | treatment room / gym floor | classroom / hall table |
| Equipment | camera rig, jetter, gauges | reformers | — |
| Participant (demand side) | customer (1 per job) | patient (1 per job) | student (1–4 per job) |
| Skill / tag | gas licence, HVAC 608, backflow | discipline, dry needling, women's health | subject × level |
| Location | customer address (drives travel) | — (single site) | — (single site) |
| Grid | 15 min × 1 day, rolling | 15 min × 1 week | 30 min × 1 week, recurring termly |

Immediate observation: **no anchor uses every entity, and no two anchors use
the same subset.** That is the intended pressure. Venue is absent in A;
Equipment is absent in C; Location is meaningful only in A; Participant is a
1:1 job attribute in A and B but a many-per-job decision in C.

## Hard constraints

| # | Constraint | A | B | C | Class | PrepTime provenance |
|---|---|:-:|:-:|:-:|---|---|
| H1 | **Job fulfillment** — each job is placed the required number of times | ✓ | ✓ | ✓ | CORE | `problem.py` §3 H1 (`periods_per_week`) |
| H2 | **Resource exclusivity** — a resource does ≤1 job at any time | ✓ | ✓ | ✓ | CORE | `problem.py` §4 H2 |
| H3 | **Job single-resource** — ≤1 resource per job per time | ✓ | ✓ | ✓ | CORE | `problem.py` §5 H3 |
| H4 | **Qualification** — only skill-matched resources may be assigned | ✓ | ✓ | ✓ | CORE | `problem.py` §2 (`qualified_teachers`); `assignment_bridge.py` var creation |
| H5 | **Resource availability** — no assignment outside working windows | ✓ | ✓ | ✓ | CORE | `problem.py` §2 (`unavailable_slots`) |
| H6 | **Job duration / contiguity** — a job occupies L consecutive slots | ✓ | ✓ | ✓ | CORE | `problem.py` §1b anchor-period model (`session_length_periods`) |
| H7 | **Job time window** — job must start/finish within an allowed interval | ✓ | ✓ | ✓ | CORE | **NEW** (PrepTime pins days via `day_pattern`; it has no general earliest/latest window) |
| H8 | **Resource max load** — Σ weighted job duration per resource ≤ cap | ✓ | ✓ | ✓ | CORE | `problem.py` §4b H4 (credit-weighted); `assignment_bridge.py` `max_load` |
| H9 | **Resource max job count** — count of jobs per resource per scope ≤ cap | ✓ | – | ✓ | TEMPLATE | `assignment_bridge.py` `max_sections` |
| H10 | **Assignment pins** — user-fixed resource and/or time is honored | ✓ | ✓ | ✓ | CORE | `pin_semantics.py`, `solver_bridge.translate_pins`, `assignment_bridge` `T2.pin` |
| H11 | **Venue linkage** — a placed job occupies exactly one venue | – | ✓ | ✓ | CORE (of the venue-bearing subset) | `problem.py` §10e HR1 |
| H12 | **Venue exclusivity** — ≤1 job per venue per time | – | ✓ | ✓ | CORE (same subset) | `problem.py` §10f HR2 |
| H13 | **Venue capacity** — participant count ≤ venue capacity | – | ✓ | ✓ | TEMPLATE (capacity 1 in B, 4–8 in C) | `problem.py` §10b HR3 |
| H14 | **Venue feature requirement** — job requiring tag T only in venues with T | – | ✓ | ✓ | CORE (same subset) | `problem.py` §10d HR5 |
| H15 | **Venue availability** — venue closed at given times | – | ✓ | ✓ | CORE (same subset) | `problem.py` §10c HR4 |
| H16 | **Participant exclusivity** — a participant is in ≤1 job at a time | ✓ | ✓ | ✓ | CORE | **NEW**; nearest relative is `problem.py` §3b H_cohort (cohort conflict) but that keys on a static group label, not a per-entity calendar |
| H17 | **Participant availability** — no job outside a participant's window | ✓ | ✓ | ✓ | CORE | **NEW** (subsumes A's promised customer window — see §Decision D1) |
| H18 | **Changeover buffer** — required idle time between consecutive jobs of one resource | ✓ | ✓ | – | TEMPLATE (constant in B, sequence-dependent in A) | **NEW**; `ConstraintSet.prep_time` flag exists but is unimplemented |
| H19 | **Equipment exclusivity** — ≤ N concurrent jobs may hold a shared asset | ✓ | ✓ | – | TEMPLATE (N=1 in A, N=3 for reformers in B) | **NEW**; `ConstraintSet.equipment_tags` flag exists, unimplemented |
| H20 | **Max consecutive working slots** | – | ✓ | – | TEMPLATE | `problem.py` §9a-2 H_consec |
| H21 | **Minimum break per day** | – | ✓ | – | TEMPLATE | `problem.py` §9a-3 H_free |
| H22 | **Job precedence** — job J2 starts after J1 ends | ✓ | – | ✓ | TEMPLATE | `problem.py` §6 H6 (slot ordering) |
| H23 | **Multi-resource job** — a job requires k≥2 resources, with per-slot role qualifications | ✓ | – | – | QUIRK → own template | **NEW**; `ConstraintSet.co_teaching` flag exists, unimplemented |
| H24 | **Group formation** — which participants share a job is a decision | – | – | ✓ | QUIRK → own template | **NEW**; no PrepTime ancestor (class rosters are fixed inputs) |
| H25 | **Co-occurrence** — two jobs must be placed in the same/adjacent block | – | – | ✓ | QUIRK → own template | **NEW** |
| H26 | **Travel feasibility** — consecutive jobs of one resource must be separated by ≥ drive time between their locations | ✓ | – | – | QUIRK → parameterization of H18 | **NEW** |

## Soft objectives

| # | Objective | A | B | C | Class | PrepTime provenance |
|---|---|:-:|:-:|:-:|---|---|
| S1 | **Coverage / fulfillment deficit** — minimize unplaced jobs (when H1 is relaxed to soft) | ✓ | ✓ | ✓ | CORE | `assignment_bridge.py` `coverage_deficit` (min-load/min-sections slacks) |
| S2 | **Resource × time preference** — penalize disliked times | ✓ | ✓ | ✓ | CORE | `problem.py` §8 `teacher_preferences` |
| S3 | **Resource × job preference** — penalize a disliked resource-for-this-job pairing | ✓ | ✓ | ✓ | CORE | **NEW dimension.** PrepTime's penalty is resource×time only; all three anchors need resource×job (requested technician, requested practitioner, requested tutor). Closest ancestor is `assignment_bridge`'s `entitlement_rank`, which is per-resource, not per-pair |
| S4 | **Gap minimization** — prefer contiguous work per resource | – | ✓ | ✓ | CORE (of that subset) | `problem.py` §9 `teacher_gaps` (before/after/gap reification) |
| S5 | **Minimum-load shortfall** — resources want at least X hours | – | – | ✓ | TEMPLATE | `assignment_bridge.py` soft `min_load` / `min_sections` slack |
| S6 | **Load fairness** — spread work evenly across comparable resources | ✓ | ✓ | ✓ | CORE | Partial: `entitlement_rank`/`subrank` express *ordered* preference, not *even* spread. Even-spread is **NEW** |
| S7 | **Spread related jobs apart** — a participant's repeat jobs on different days | – | ✓ | ✓ | TEMPLATE | `problem.py` §11 `distribute_sections` (collide booleans) |
| S8 | **Resource continuity** — related jobs of one participant get the same resource | – | ✓ | ✓ | CORE (of that subset) | **NEW** |
| S9 | **Venue fit** — minimize wasted capacity | – | – | ✓ | TEMPLATE | `problem.py` `optimize_room_fit` (decoupled pass 2) |
| S10 | **Travel time minimization** | ✓ | – | – | QUIRK → **not in v0** | **NEW** (see §Non-goals) |
| S11 | **Priority/entitlement ordering of resources** | – | – | – | Not required by any anchor | `assignment_bridge.py` `entitlement_rank`/`entitlement_subrank` — a PrepTime-specific (union seniority) concept. **Excluded from library v0**; re-add only if a real customer needs it |

## Where the anchors disagree — decisions

The plan's rule: where the three disagree, the abstraction owes a written
decision. Six disagreements surfaced.

### D1. Is the demand-side party an entity or a job attribute?

- A treats it as an attribute: the job carries a promised window; the
  customer has no calendar we manage.
- B and C treat it as an entity: a patient must not be double-booked, a
  student has an availability grid and appears in many jobs.

**Decision: `participant` is a first-class, optional entity.** A models its
customer as a participant whose availability is exactly the promised window
and who appears in exactly one job. This collapses H7 (job time window) and
H17 (participant availability) into one mechanism, and it means the same
encoding serves all three anchors. The alternative — job-level windows plus a
separate participant calendar — duplicates the constraint and would have
diverged the moment a customer had two jobs on one day (which happens: a
quote and the resulting install).

Cost of this decision: A instantiates one participant per job, which is
pure overhead in variable count. Accepted — the participant contributes no
decision variables of its own, only masks on existing ones.

### D2. Is place a scarce resource or a travel cost?

- B and C: place is a scarce, typed, exclusive resource (a room).
- A: there is no place to allocate, but geography imposes sequencing cost.

**Decision: two distinct concepts, never conflated.** `venue` is an
allocatable entity (H11–H15). `location` is an *attribute of a job* used only
by the sequence-dependent changeover template (H18/H26). A job may have a
venue, a location, both, or neither. Conflating them — "the customer address
is a venue of capacity 1" — was considered and rejected: it would create
~22 single-use venue entities per day in A, inflate the Y-variable
cross-product that PrepTime already found to be the source of its
bound-proof stall, and buy nothing.

### D3. Uniform grid vs. variable job durations

- PrepTime: uniform periods; a session is L consecutive periods via the
  anchor-period model.
- A needs 15-minute granularity with jobs from 30 min to 4 h (2–16 slots).
- C is coarse (30 min, 2–3 slots).

**Decision: keep the uniform fine-grained grid + duration-in-slots anchor
model for v0. Do not introduce CP-SAT interval variables / `NoOverlap`.**
Rationale: the anchor model is the encoding we already have working evidence
for, and the grid sizes are modest (A: 48 slots × 22 jobs × 7 resources; B:
52 slots/day × 5 days; C: 26 slots × 5 days). Interval variables would be
the natural fit for A and are the obvious M3 experiment if the anchor model
stalls, but adopting them in M2 on paper — with no bench data — would be
choosing an encoding by aesthetics.

**Flagged risk for M3:** this is the decision most likely to be reversed by
benchmark evidence. M3's bench harness must measure it explicitly on A.

### D4. What unit is load measured in?

- A: hours, and separately job count (a tech doing 8 quotes has a light
  hour-load but an unmanageable day).
- B: appointment count per day, loosely.
- C: hours, with a *minimum* as well as a maximum.

**Decision: one integer-scaled `weight` per job (semantics per instance —
hours, credits, whatever the skin calls it) feeding H8, plus a separate
count-based bound H9.** This is exactly PrepTime's existing split
(`max_load` in credits vs `max_sections` in count) and it already generalizes;
`credits_scale` becomes `weight_scale`.

### D5. Is assignment separable from placement?

- B and C: yes. Choosing the practitioner/tutor barely constrains the time
  beyond their availability, which Stage 1 already knows.
- A: **no.** Whether tech 3 can take a job at 14:00 depends on where tech 3
  is at 13:30 — a Stage-2 fact.

This is the deepest disagreement and it is a *solve-architecture* decision,
not a constraint-library one. It is resolved in `schema-and-library-v0.md`
§Solve stages (summary: two stages retained; A runs Stage 1 with a
travel-aware admissibility relaxation and a bounded feedback loop, and pure
travel-time *optimization* is deferred past v0).

### D6. Is group composition an input or an output?

- A and B: each job has exactly one participant, fixed at intake.
- C: the center wants the solver to form groups of 2–4 same-level students.

**Decision: participants-per-job is an input by default; `group_formation`
is an opt-in template (H24) that makes the participant→job membership a
decision, bounded by a level/tag equality requirement and a capacity.** It
gets its own library page. This was the Phase 4 yellow finding and it is the
one place where v0 grew beyond the constraints enumerable in Phase 2's first
pass.

Explicitly rejected alternative: letting users declare arbitrary "these
entities must match on this field" predicates. That is the meta-language,
and it is permanently out of scope (`rules/shared.md` §Product doctrine).
`group_formation` is one hand-encoded template with a fixed matching key,
not a general predicate facility.

## Non-goals confirmed by this matrix

- **S10 travel-time minimization** — A wants it; v0 provides feasibility
  (H26) only. Making drive time an objective term over a resource-sequencing
  model is a routing problem, and routing-plus-scheduling in one CP-SAT model
  is the fastest known way to lose interactive solve latency. Revisit with
  bench evidence in M6, not by assertion.
- **S11 entitlement ranking** — PrepTime-specific; excluded from v0.
- **Coverage-style rostering** — family non-goal; no anchor needs it (all
  three take resource availability as an input).
- **Intra-day emergency insertion (A)** — a reoptimization *workflow*
  (warm-start + fix-and-optimize, M6), not a constraint. The matrix records
  it here so nobody encodes it as one.
- **Overtime cost (A), revenue yield (B)** — money-valued objectives; no v0
  template.

## Transfer measurement

Of 26 hard-constraint rows and 11 objective rows (37 total):

| Bucket | Count | Share |
|---|---:|---:|
| Direct PrepTime ancestor (port the encoding) | 20 | 54% |
| NEW — M3 must design the encoding | 15 | 41% |
| Present in PrepTime but excluded from v0 | 2 | 5% |

The 54% direct-transfer figure is the concrete answer to the roadmap's
"how much of the paid-for CP-SAT expertise carries over" question, and it is
consistent with the roadmap's estimate that `problem.py`/`solver.py` transfer
as *patterns*, not code.

The 15 NEW rows are not uniformly risky. Ranked by encoding risk for M3:

1. **H24 group_formation** — introduces participant→job membership
   variables; a genuinely new variable class and the only row that enlarges
   the model's decision structure.
2. **H26/H18 sequence-dependent changeover** — pairwise ordering over a
   resource's jobs. Classic source of a weak LP bound; PrepTime's
   bound-proof-stall lesson applies directly.
3. **H19 equipment exclusivity with N>1** — a cumulative-style constraint on
   a fine grid.
4. **S8 resource continuity** — equality of assigned resource across a job
   set; cheap to encode, but couples Stage 1 decisions that were previously
   independent, which may hurt Stage 1's own bound proof.
5. **S6 even-spread fairness** — min-max or deviation objectives are
   notoriously bad for CP-SAT bound proofs. Encode as a bounded-deviation
   *constraint* first, objective second.
6. **H16/H17 participant calendars, S3 resource×job preference, H7 windows**
   — mechanically simple masks and linear penalty terms; low risk.

**Acceptance check:** all three anchors enumerated; every row classified
CORE/TEMPLATE/QUIRK; every quirk given a home (own template or explicit
non-goal); all six inter-anchor disagreements resolved with a written
decision. Every CORE and TEMPLATE row has a corresponding entry in
`schema-and-library-v0.md` §Constraint library v0.
