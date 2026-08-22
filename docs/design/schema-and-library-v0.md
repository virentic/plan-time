# Abstract Schema, Solve Stages, and Constraint Library v0

**Milestone:** M2 Phase 3 (`plans/2026-08-22-m2-design-foundations.md`)
**Inputs:** `anchor-domains.md`, `constraint-matrix.md`

> **The library is CLOSED.** A user-composable constraint meta-language is
> permanently out of scope (`rules/shared.md` §Product doctrine). Adding a
> template is a deliberate design act requiring the full one-page rigor used
> below — semantics, parameters, CP-SAT encoding sketch, anchors served,
> encoding risks. It is never a customer-request hotfix, and chat intake may
> only *select and parameterize* existing templates, never construct solver
> constraints. Adding a domain = picking templates + a vocabulary skin.

## 1. Entity schema

Nouns only. No entity carries behavior, and no entity carries constraint
semantics — semantics live entirely in the template library (§3).

### `resource`

The thing whose time is allocated and which must be qualified.

| Field | Type | Notes |
|---|---|---|
| `id` | stable id | |
| `skills` | set of tag | matched against `job.required_skills` |
| `availability` | slot mask | hard input, never a decision |
| `max_weight`, `min_weight` | scaled int, optional | with `weight_scope` (a horizon subset) |
| `max_jobs`, `min_jobs` | int, optional | with `jobs_scope` |
| `min_enforcement` | `hard` \| `soft` | soft ⇒ slack variable |
| `time_preference` | per-slot int penalty | 0 = preferred; unavailable is `availability`, not a penalty |
| `max_consecutive`, `min_free_per_day` | int, optional | |
| `home_location` | location ref, optional | start/end point for changeover chains |

### `job`

The unit of demand: needs a time, a qualified resource, optionally a venue,
equipment, and participants.

| Field | Type | Notes |
|---|---|---|
| `id` | stable id | |
| `duration` | int slots | ≥1; variable across jobs |
| `occurrences` | int | how many placements the job requires (default 1) |
| `required_skills` | set of tag | |
| `weight` | scaled int | feeds `load_bound`; unit is per-instance (hours, credits, …) |
| `window` | (earliest, latest) or slot mask, optional | |
| `day_pattern` | list of day idx, optional | ported anchor-period model |
| `needs_venue` | bool | |
| `required_venue_tags` | set of tag | |
| `required_equipment` | multiset of tag | |
| `participants` | list of participant ref | fixed unless `group_formation` is on |
| `location` | location ref, optional | **not** a venue — see D2 |
| `resource_preference` | map resource→int penalty | 0 = preferred |
| `job_group` | tag, optional | keys `resource_continuity` and `job_spread` |

### `venue`

An allocatable place. Absent in Anchor A entirely.

`id`, `capacity` (int), `tags` (set), `availability` (slot mask).

### `equipment`

A shared, exclusive, non-place asset with a concurrency count.

`id`, `tag`, `count` (int ≥1), `availability` (slot mask).

### `participant`

The demand-side party with its own calendar. Contributes masks and
exclusivity, never its own placement decision (unless `group_formation` is
on, which makes *membership* a decision but still not placement).

`id`, `availability` (slot mask), `tags` (set — the `group_formation`
matching key, e.g. subject level).

### `skill` / `tag`

A flat opaque string namespace. Deliberately not a hierarchy: level ordering
("Year 9 ≤ Extension 2") is expressed by *listing* the tags a resource holds,
not by a subsumption relation the solver must reason over. A hierarchy is a
relationship facility, and relationship facilities are how meta-languages
begin.

### `time_grid` / `horizon`

Uniform slots. `n_days`, `slots_per_day`, `slot_minutes`, and a `scope` label
per slot-range used by `weight_scope`/`jobs_scope`. Slot index
`s = day * slots_per_day + period`, identical to PrepTime.

### `location`

`id`, plus a `travel_matrix` of pairwise slot-counts. A static input — v0
never calls a routing service or recomputes travel during solve.

### `assignment pin`

A user-fixed decision that the solver must honor.

`kind` ∈ {`resource_of_job`, `time_of_job`, `venue_of_job`}, `subject_id`,
`value`. Day-vs-period honoring semantics port directly from
`prep-time-web/src/pin_semantics.py` — a `time_of_job` pin always fixes the
period; it fixes the day only for a single-occurrence job with no
`day_pattern`.

### 1.1 Vocabulary mapping

This table is the future input to the chat configurator and the UI skins
(M4/M5), and it is the reason the engine can be abstract while the product
presents as vertical.

| Schema | PrepTime | A: dispatch | B: clinic | C: tutoring |
|---|---|---|---|---|
| resource | teacher | technician | practitioner | tutor |
| job | class / section | job / work order | appointment | session |
| job.occurrences | periods_per_week | 1 | 1 | sessions per week |
| job.duration | session_length_periods | job length | appointment length | 60/90 min |
| venue | room | *(none)* | treatment room / gym floor | classroom / table |
| venue.capacity | room capacity | — | 1 | seats |
| equipment | *(unimplemented flag)* | camera rig / jetter | reformer | — |
| participant | *(student cohort label)* | customer | patient | student |
| skill/tag | qualification | licence / certification | discipline / scope | subject × level |
| job.weight | credits | hours | appointment units | hours |
| job.job_group | course | customer / property | care episode | enrolment package |
| job.location | — | customer address | — | — |
| time_grid | day × period | 15 min, 1 day | 15 min, 1 week | 30 min, 1 week |
| horizon | term | rolling day | week | term week |

Terminology discipline: **the engine, tests, and schema use only the left
column.** School vocabulary is not to reappear here, and the anchors' own
vocabulary belongs in the skin layer (M4), not in the model builder — this is
the specific mistake `rules/coder.md` was written to prevent.

## 2. Solve stages

### 2.1 The inherited decomposition

PrepTime solves in two stages:

- **Stage 1 — assign** (`prep-time-web/src/assignment_bridge.py`): choose
  which resource does which job. Variables `x[job, resource]`. Knows about
  qualification, load bounds, pins. Knows nothing about time beyond scope
  labels.
- **Stage 2 — place** (`solver_bridge.py` → `problem.py`/`solver.py`): with
  resources effectively fixed, place jobs on the grid and allocate venues.
  Variables `X[resource, job, slot]`, `Y[job, slot, venue]`.
- **Pass 2b — venue fit** (`problem.optimize_room_fit`): once placement is
  frozen, re-optimize venue choice per slot as independent bipartite
  matchings.

**Decision: the decomposition transfers to v0 unchanged in shape.** Its
justification is not elegance, it is the measured bound-proof failure
recorded in
`prep-time-web/plans/debug/2026-07-03-stage2-optimality-stall-after-teacher-fix.md`:
once resources are fixed, optimizing over the full job×slot×venue
cross-product becomes intractable for CP-SAT. Pass 2b exists because that
sub-problem decomposes exactly per slot. Both facts are properties of the
constraint structure, not of school scheduling, so both carry over.

### 2.2 Stage assignment of every template

| Stage | Templates |
|---|---|
| Stage 1 (assign) | `skill_match`, `load_bound`, `resource_continuity`, `load_fairness`, `resource_preference`, resource pins |
| Stage 2 (place) | `job_fulfillment`, `resource_exclusivity`, `job_duration`, `time_window`, `resource_availability`, `participant_exclusivity`, `venue_allocation`, `venue_capacity`, `equipment_exclusivity`, `changeover_buffer`, `work_pattern_limits`, `job_precedence`, `co_occurrence`, `time_preference`, `gap_compaction`, `job_spread`, time/venue pins |
| Stage 1.5 | `group_formation` (see §2.4) |
| Pass 2b | `venue_fit` |
| Both | `multi_resource_job` (role assignment in 1, co-placement in 2) |

### 2.3 Where the anchors strain it

**Anchor A: travel couples the stages (matrix D5).** Stage 1 would happily
give tech 3 two jobs 40 km apart in adjacent windows; only Stage 2 discovers
it is impossible. Three options were considered:

1. *Single-stage model for A.* Rejected for v0 — it discards the one
   architectural decision we have hard evidence for, on a domain with the
   tightest latency requirement of the three.
2. *Sequential with bounded feedback.* Stage 1 assigns using a
   **travel-aware admissibility relaxation** — for each (resource, job) pair,
   a necessary condition derived from the job's window and the resource's
   home location; and a per-resource *capacity* bound that charges each job
   its duration plus the minimum travel to reach it. If Stage 2 returns
   infeasible, the offending (resource, job) pairs are fed back as Stage 1
   nogoods and Stage 1 re-runs, bounded to **3 iterations** before the run is
   reported as infeasible with the failing pairs surfaced to the user.
3. *Defer mobile resources past v0.* Rejected — it would remove the anchor
   chosen specifically to stress the design, which defeats the rule of three.

**Decision: option 2.** The relaxation is a necessary-condition bound, so it
never excludes a feasible assignment; the loop only tightens. The iteration
cap makes worst-case latency bounded and observable.

**Flagged for M3:** the feedback loop's convergence is unproven on paper. M3's
bench harness must report the iteration-count distribution on Anchor A
instances; a distribution that hits the cap more than rarely is the trigger
to reconsider option 1 (or interval variables, matrix D3) — with data.

**Anchor C: group formation precedes both stages.** Which students share a
session determines the session's participant set, which determines its venue
capacity requirement and its combined availability mask — inputs Stage 2
needs. It cannot sit inside Stage 2 without reintroducing exactly the kind of
cross-product that broke `room_fit`.

### 2.4 Stage 1.5

**Decision: `group_formation` runs as its own stage between 1 and 2.** It
partitions the participants of a `job_group` into sessions subject to the
capacity and tag-equality requirements, maximizing the intersection of the
group's availability masks (a group whose members share no free slot is
useless downstream). Its output — concrete jobs with fixed participant sets —
is an ordinary Stage 2 input, so no other template learns about it.

This keeps the decomposition at three sequential stages plus a matching pass,
each with a single decision class. The alternative (fusing formation into
Stage 2) trades a clean interface for the exact cross-product blow-up the
PrepTime debug record warns about.

### 2.5 Warm start

`prep-time-web/src/solver_hints.py` ports near-verbatim. Its staleness
taxonomy (classes A–E), the stable-id discipline, the coverage gate
(`SOLVER_HINT_MIN_COVERAGE`, default 0.75), and the finding that
`repair_hint` is actively harmful all apply unchanged — they are properties of
CP-SAT hinting, not of the school model. Stable ids in v0 are
`job.id`/`resource.id`; the grid-remap invalidation rule (`_grid_matches`)
keys on `n_days × slots_per_day`.

This machinery is the measured 15.6× win that superseded the GNN program
(roadmap §Strategic context), and Anchor A — which re-solves a mutating board
dozens of times a day — is the domain where it pays the most. That is a
substantive reason A belongs in the anchor set beyond schema spread.

## 3. Constraint library v0

25 templates. Each entry: semantics (plain + formal), parameters, CP-SAT
sketch, anchors served, encoding risks. (T25 was added during Phase 4, which
caught it missing — see `expressibility-check.md` §Library correction.) `X[r,j,s]` is the Stage-2 boolean
"resource r runs job j starting/occupying slot s"; `Y[j,s,v]` the venue
boolean; `x[j,r]` the Stage-1 assignment boolean — all named after their
PrepTime ancestors deliberately.

### T1 `job_fulfillment`

- **Semantics:** every job is placed exactly `occurrences` times. Soft mode
  allows shortfall at a cost.
- **Formal:** Σ_{r,s} X[r,j,s] = occurrences(j) — or `+ deficit[j] ≥` when soft.
- **Params:** `occurrences`, `enforcement` (hard|soft), `deficit_cost`.
- **CP-SAT:** direct port of `problem.py` §3 H1; soft mode borrows the slack
  pattern from `assignment_bridge.py`'s `min_load` soft branch.
- **Anchors:** A, B, C. **Risk:** none material.

### T2 `resource_exclusivity`

- **Semantics:** a resource does at most one job at a time; a job has at most
  one resource per slot.
- **Formal:** ∀r,s: Σ_j X[r,j,s] ≤ 1. ∀j,s: Σ_r X[r,j,s] ≤ 1.
- **Params:** none (always on).
- **CP-SAT:** port of `problem.py` §4 H2 and §5 H3, plus the derived
  `busy[r,s]` indicator (§9a) that `gap_compaction` and
  `work_pattern_limits` reuse.
- **Anchors:** A, B, C. **Risk:** none; `busy` must be created even when
  gaps are disabled, since three other templates depend on it.

### T3 `skill_match`

- **Semantics:** only resources holding all of a job's required skills may be
  assigned.
- **Formal:** required_skills(j) ⊄ skills(r) ⇒ x[j,r] = 0 and ∀s X[r,j,s]=0.
- **Params:** `required_skills` per job.
- **CP-SAT:** Stage 1 simply omits the variable (`assignment_bridge.py`
  creates `x` only for qualified pairs); Stage 2 fixes to 0 (`problem.py` §2).
  Omission is preferred to fixing wherever the variable is not needed
  elsewhere.
- **Anchors:** A, B, C. **Risk:** the **sparse-var trap** from PrepTime's
  encoding lessons — omitting variables makes downstream `sum(...)` loops
  silently skip terms. Every template that sums over `X` must guard on
  membership, exactly as `problem.py` does with `if (t,c,s) in X`.

### T4 `resource_availability`

- **Semantics:** no assignment outside a resource's working windows.
- **Formal:** s ∉ availability(r) ⇒ X[r,j,s] = 0.
- **Params:** `availability` slot mask.
- **CP-SAT:** port of `problem.py` §2 (`unavailable_slots`). For a job of
  duration L, mask every slot of the occupied run, not just the anchor.
- **Anchors:** A, B, C. **Risk:** the duration interaction is the easy bug —
  masking only the anchor slot lets a 4-hour job run past a technician's shift
  end.

### T5 `job_duration`

- **Semantics:** a job occupies `duration` consecutive slots within one day.
- **Formal:** anchor a(j) ∈ [0, slots_per_day − L]; occupied slots
  {d·P + a + k : k ∈ [0,L)}.
- **Params:** `duration`, optional `day_pattern`.
- **CP-SAT:** port of the anchor-period model, `problem.py` §1b, including
  the `active[j,s]` reification and the "slots outside `day_pattern` are
  always inactive" clause.
- **Anchors:** A, B, C. **Risk:** highest-variable-count template in the
  library; A's 16-slot jobs on a 48-slot grid are its stress case. This is
  the template that `NoOverlap`/interval variables would replace if matrix D3
  is reversed — keep it isolated behind a single builder function so the
  swap is a local change.

### T6 `time_window`

- **Semantics:** a job may only be placed inside an allowed interval or mask.
  Subsumes participant availability, which intersects into the same mask.
- **Formal:** s ∉ window(j) ∩ ⋂_{p ∈ participants(j)} availability(p) ⇒
  active[j,s] = 0.
- **Params:** `earliest`, `latest` or explicit mask; `enforcement`
  (hard|soft with lateness cost).
- **CP-SAT:** mask on `active[j,s]`; the intersection is precomputed in the
  builder, so the model sees one mask regardless of participant count. **NEW**
  — no PrepTime ancestor.
- **Anchors:** A (promised windows — the constraint the dispatcher cares
  about most), B, C. **Risk:** low, provided the intersection is computed
  once and cached rather than re-derived per template.

### T7 `load_bound`

- **Semantics:** weighted work per resource, and job count per resource, lie
  within bounds over a scope.
- **Formal:** min_w(r) ≤ Σ_{j ∈ scope} weight(j)·x[j,r] ≤ max_w(r); same for
  counts.
- **Params:** `max_weight`, `min_weight`, `weight_scope`, `max_jobs`,
  `min_jobs`, `jobs_scope`, `min_enforcement`, `weight_scale`.
- **CP-SAT:** port of `assignment_bridge.py` §Constraint 2 wholesale —
  including assumption-literal wrapping of every hard bound for IIS
  extraction (`T1.max_load.<id>` etc.), and slack variables for soft minima.
  Stage 2 keeps `problem.py` §4b as a redundant check.
- **Anchors:** A (hours + job count, matrix D4), B, C (min hours for
  part-time tutors). **Risk:** none new. The IIS labelling is the highest-value
  part of this port — it is what turns "INFEASIBLE" into a sentence a user
  can act on, and it should be preserved for *every* hard template, not just
  this one.

### T8 `pins`

- **Semantics:** user-fixed resource, time, or venue for a job is honored
  absolutely.
- **Formal:** pin ⇒ the corresponding variable is fixed to 1 and its
  alternatives to 0.
- **Params:** `kind`, `subject_id`, `value`.
- **CP-SAT:** port `solver_bridge.translate_pins` and `pin_semantics.py`
  verbatim, including the day-vs-period rule.
- **Anchors:** A, B, C. **Risk:** pins are the main source of user-visible
  infeasibility, so they must carry assumption literals (`T2.pin.<id>`) —
  PrepTime already does this. The day-honoring predicate must stay
  single-sourced; PrepTime's parity test between Python and JS is the
  precedent to port when a JS side exists (M4).

### T9 `venue_allocation`

- **Semantics:** a placed job needing a venue occupies exactly one; a venue
  holds at most one job at a time; feature and availability requirements are
  respected.
- **Formal:** Σ_v Y[j,s,v] = active[j,s] (when `needs_venue`);
  ∀s,v: Σ_j Y[j,s,v] ≤ 1; tag/availability violations fixed to 0.
- **Params:** `needs_venue`, `required_venue_tags`, venue `tags`,
  `availability`.
- **CP-SAT:** port of `problem.py` §10c–10f (HR1, HR2, HR4, HR5).
- **Anchors:** B, C. **Risk:** the `Y` cross-product is where PrepTime's
  bound proof stalled. Pass 1 must use `Y` **only to prove a compatible venue
  exists** — never to optimize it (see T22).

### T10 `venue_capacity`

- **Semantics:** a job's participant count must not exceed its venue's
  capacity.
- **Formal:** |participants(j)| > capacity(v) ⇒ Y[j,s,v] = 0.
- **Params:** `capacity`.
- **CP-SAT:** port of `problem.py` §10b HR3 — a static pre-filter, not a
  constraint over variables, because participant counts are known before
  solve (after Stage 1.5 when `group_formation` is on).
- **Anchors:** B (capacity 1), C (4–8). **Risk:** none, but it is only static
  because `group_formation` runs first. If formation ever fuses into Stage 2,
  this becomes a real constraint — another reason §2.4's staging matters.

### T11 `participant_exclusivity`

- **Semantics:** a participant is in at most one job at a time.
- **Formal:** ∀p,s: Σ_{j : p ∈ participants(j)} active[j,s] ≤ 1.
- **Params:** none (implied by participant membership).
- **CP-SAT:** **NEW**, but structurally identical to `problem.py` §3b
  H_cohort with the static group label replaced by participant membership —
  so the encoding is a known quantity even though the concept is new.
- **Anchors:** A (a customer with a quote and an install), B, C. **Risk:**
  low. Row count is Σ_p |jobs(p)| × slots; in C that is ~150 × 3 × 130,
  which is comfortable.

### T12 `changeover_buffer`

- **Semantics:** consecutive jobs of the same resource must be separated by a
  minimum idle time. Constant, or dependent on the pair of jobs.
- **Formal:** for jobs j1, j2 and resource r, if both are assigned to r and
  j2 starts after j1: start(j2) ≥ end(j1) + buffer(j1, j2).
- **Params:** `buffer` (constant) **or** `buffer_matrix` keyed on
  `job.location` pairs; `include_home` (charge travel from/to
  `resource.home_location`).
- **CP-SAT:** **NEW.** For each resource and each ordered pair of its
  candidate jobs, a boolean `seq[r,j1,j2]` with reified implications, plus
  the disjunction seq ∨ seq_reverse when both are assigned to r. A cheaper
  redundant form worth adding for propagation: forbid the *pair* of anchors
  directly — for every (s1, s2) violating the buffer, `¬(X[r,j1,s1] ∧
  X[r,j2,s2])` — which needs no new variables and prunes early.
- **Anchors:** A (travel — matrix H26 is exactly this template with a
  location-keyed matrix), B (5–10 min room cleanup).
- **Risk:** **highest-risk template in the library.** Pairwise ordering gives
  a weak LP relaxation, which is precisely the shape that produced PrepTime's
  bound-proof stall. Mitigations to try in M3, in order: (a) the redundant
  pair-forbidding clauses above, (b) restrict pairs to those whose windows
  can actually overlap-conflict, (c) if it still stalls, accept FEASIBLE
  rather than OPTIMAL for A and let warm-start carry solution quality across
  re-solves.

### T13 `equipment_exclusivity`

- **Semantics:** at most `count` jobs may hold a given equipment tag
  concurrently.
- **Formal:** ∀tag,s: Σ_j demand(j,tag)·active[j,s] ≤ count(tag).
- **Params:** `count`, `availability`, per-job `required_equipment` multiset.
- **CP-SAT:** **NEW**, but a plain per-slot cumulative sum over `active` —
  no new variables. Fills the long-standing unimplemented
  `ConstraintSet.equipment_tags` flag.
- **Anchors:** A (camera rig, jetter — count 1), B (3 reformers).
- **Risk:** low. Note it is deliberately *not* modelled as a venue: it has a
  count, no tags-per-instance, and no linkage requirement (see matrix D2).

### T14 `work_pattern_limits`

- **Semantics:** cap consecutive busy slots; guarantee minimum free slots per
  day.
- **Formal:** ∀d, windows of k+1: Σ busy ≤ k. ∀d: Σ_p busy[r,d,p] ≤ P − f.
- **Params:** `max_consecutive` (k), `min_free_per_day` (f).
- **CP-SAT:** direct port of `problem.py` §9a-2 and §9a-3.
- **Anchors:** B (30 min break in any 5-hour stretch). **Risk:** none. Note
  the ported encoding counts *slots*, so on a 15-minute grid "max 5
  consecutive appointments" must be converted to slots by the builder, not
  passed through as 5.

### T15 `job_precedence`

- **Semantics:** job j2 may not start before job j1 finishes.
- **Formal:** start(j2) ≥ start(j1) + duration(j1), via
  start(j) = Σ_{r,s} s·X[r,j,s].
- **Params:** `predecessors` per job, optional `min_gap`.
- **CP-SAT:** port of `problem.py` §6 H6, generalized from "strictly later
  slot" to "later by at least duration + min_gap".
- **Anchors:** A (quote → install; original → warranty callback), C (level
  prerequisites). **Risk:** the linear `start` expression is only valid when
  the job has exactly one occurrence. For multi-occurrence jobs (C's weekly
  packages) precedence must be defined per occurrence or rejected by the
  builder — PrepTime has the same latent limitation and simply never hit it.
  The builder must raise, not silently mis-encode.

### T16 `multi_resource_job`

- **Semantics:** a job requires k ≥ 2 resources simultaneously, each
  satisfying a role's skill requirement.
- **Formal:** ∀s: Σ_r X[r,j,s] = k·active[j,s], with a per-role qualification
  mask, and at most one resource per role.
- **Params:** `roles` (list of skill sets), `k` implied.
- **CP-SAT:** **NEW.** Relaxes T2's job-side "≤1 resource per slot" to "= k
  when active", so the two templates are coupled and must be built together.
  Fills the unimplemented `ConstraintSet.co_teaching` flag.
- **Anchors:** A only (apprentice may not work unaccompanied on licensed
  work). **Classified QUIRK** — it earns a template rather than a skin hack
  because the encoding is clean and the pattern (two-person crew, supervising
  clinician, co-taught class) recurs across the whole family.
- **Risk:** symmetry. Two interchangeable qualified resources for the same
  role produce equivalent solutions the solver will enumerate. Break it with
  an index-ordering constraint on same-role resources — a known CP-SAT
  idiom, cheap to add, easy to forget.

### T17 `group_formation`

- **Semantics:** partition a pool of participants into jobs of bounded size,
  where all members of a job share a matching tag.
- **Formal:** membership booleans m[p,j] over the candidate jobs of a
  `job_group`; Σ_j m[p,j] = required_sessions(p); Σ_p m[p,j] ≤ capacity(j);
  m[p,j] = 0 unless key_tag(p) = key_tag(j). Objective: maximize
  Σ_j |⋂_{p: m[p,j]} availability(p)| (approximated — see below).
- **Params:** `capacity`, `key_tag` (the single fixed matching field),
  `min_size`.
- **CP-SAT:** **NEW**, its own stage (§2.4). The availability-intersection
  objective is not linear, so v0 approximates it: for each (job, slot) a
  boolean `feasible[j,s]` constrained to imply every member is free, and the
  objective maximizes Σ feasible[j,s] with a hard floor of `min_slots ≥
  duration`. That floor is what actually prevents an unschedulable group; the
  soft term merely leaves downstream room.
- **Anchors:** C only. **Classified QUIRK with its own template.** This is
  the Phase 4 yellow finding, added under this rigor rather than admitted as
  a general predicate.
- **Risk:** the only template that adds a new *decision class*, so it is the
  one most likely to surprise M3. `key_tag` is deliberately a **single fixed
  field**, not a user-supplied predicate — that restriction is what keeps
  this a template instead of the first brick of a meta-language. Symmetry
  between identical empty candidate jobs is severe and must be broken by
  forcing non-increasing group sizes across a group's candidate jobs.

### T18 `co_occurrence`

- **Semantics:** two jobs must be placed in the same, or adjacent, time
  block.
- **Formal:** |start(j1) − start(j2)| ≤ tolerance, or start equality.
- **Params:** `tolerance` (slots), `enforcement` (hard|soft with cost).
- **CP-SAT:** **NEW.** Reified absolute difference over the linear `start`
  expressions; same single-occurrence caveat as T15.
- **Anchors:** C only (siblings scheduled together so a parent makes one
  trip). **Classified QUIRK with its own template** — the "batch these jobs
  for one trip" pattern generalizes across the family (two jobs at one
  property in A, a patient's back-to-back physio and massage in B), so it is
  worth a template even though only C needs it today. In C it is best used
  **soft**: a family will accept adjacent-but-not-simultaneous.
- **Risk:** used hard and at scale it fragments the grid badly. Default soft.

### T19 `time_preference`

- **Semantics:** penalize assigning a resource to a time it dislikes.
- **Formal:** Σ_{r,j,s} penalty(r,s)·X[r,j,s].
- **Params:** per-slot integer penalties; unavailability is T4, not an
  infinite penalty.
- **CP-SAT:** direct port of `problem.py` §8.
- **Anchors:** A, B, C. **Risk:** none.

### T20 `resource_preference`

- **Semantics:** penalize a disliked (resource, job) pairing — the requested
  technician / practitioner / tutor.
- **Formal:** Σ_{j,r} penalty(j,r)·x[j,r], in Stage 1.
- **Params:** per-pair integer penalties.
- **CP-SAT:** **NEW dimension** (PrepTime's preference is resource×time
  only), but mechanically a linear term over existing Stage-1 variables — the
  cheapest of the NEW rows.
- **Anchors:** A, B, C. **Risk:** none. Replaces PrepTime's
  `entitlement_rank`/`subrank`, which are excluded from v0 (matrix S11).

### T21 `gap_compaction`

- **Semantics:** prefer contiguous work — penalize interior idle slots.
- **Formal:** gap[r,d,p] = before ∧ after ∧ ¬busy; minimize Σ gap.
- **Params:** `weight`.
- **CP-SAT:** direct port of `problem.py` §9b–9c, including the
  before/after reification and the `gap ≥ before + after − busy − 1` lower
  bound.
- **Anchors:** B, C (a student tutor will not travel in for one isolated
  hour). Deliberately **off for A**, where travel dominates and idle time is
  a symptom, not the disease.
- **Risk:** variable count is resources × slots × 3. On C's grid that is
  ~5.5k booleans — acceptable. On A's 48-slot grid it would be cheap too, but
  it is off for a modelling reason, not a cost one.

### T22 `venue_fit`

- **Semantics:** minimize wasted venue capacity.
- **Formal:** minimize Σ (capacity(v) − |participants(j)|) over assigned
  (j,v).
- **Params:** `weight`.
- **CP-SAT:** port `problem.optimize_room_fit` — **a separate pass after
  placement is frozen**, decomposing into one small bipartite matching per
  slot.
- **Anchors:** C (don't put a pair in the 8-seat room at peak).
- **Risk:** **do not put this in the main objective.** That is not a
  preference, it is the documented cause of PrepTime's Stage-2 optimality
  stall. The library carries a `venue_fit_requested` flag exactly as
  `problem.py` does, and the main lex chain drops the term regardless of where
  a user ranked it.

### T23 `job_spread`

- **Semantics:** a participant's or group's repeated jobs should not clump.
- **Formal:** for each related pair and slot, collide[j1,j2,s] =
  active[j1,s] ∧ active[j2,s]; minimize Σ collide. Same-day variant sums over
  a day instead of a slot.
- **Params:** `granularity` (slot|day), `weight`, `job_group` key.
- **CP-SAT:** port of `problem.py` §11 `distribute_sections`, generalized
  from same-course pairs to `job_group` pairs, with a day-level variant added
  (C wants a student's two maths sessions on *different days*, which the
  slot-level ancestor does not express).
- **Anchors:** B, C. **Risk:** pair count is quadratic in group size; fine at
  anchor scale (groups of 2–3), needs a cap if a group ever grows large.

### T24 `load_fairness`

- **Semantics:** spread work evenly across comparable resources.
- **Formal:** bounded deviation — for a fairness cohort,
  load(r) ≤ mean + tolerance and ≥ mean − tolerance; soft variant penalizes
  deviation.
- **Params:** `cohort` tag, `tolerance`, `enforcement`.
- **CP-SAT:** **NEW.** PrepTime expresses *ordered* preference
  (`entitlement_rank`), not even spread.
- **Anchors:** A, B, C. **Risk:** min-max and deviation objectives are
  reliably bad for CP-SAT bound proofs. **Encode as a bounded-deviation
  hard/soft constraint first and an objective only if that proves
  insufficient** — this is the mitigation, written down before the mistake.

### T25 `resource_continuity`

- **Semantics:** all jobs sharing a `job_group` should be assigned the same
  resource.
- **Formal:** for group g and resource r, boolean `uses[g,r]` with
  x[j,r] ≤ uses[g,r] ∀ j ∈ g; minimize Σ_{g,r} uses[g,r]. Hard variant:
  Σ_r uses[g,r] = 1.
- **Params:** `job_group` key, `enforcement` (hard|soft), `weight`.
- **CP-SAT:** **NEW.** Stage 1. Cheap in variables (groups × candidate
  resources), plain linear objective.
- **Anchors:** B (care episode), C (term-long tutor relationship).
- **Risk:** couples Stage-1 decisions that were previously independent per
  job, which can weaken Stage 1's bound proof — the mechanism behind
  PrepTime's Stage-2 stall, one stage earlier. Mitigation: default **soft**
  (both anchors want soft — a locum beats a cancellation), ranked below
  coverage so it can never cause infeasibility.

### Non-goals restated

Not in the library, by decision (matrix §Non-goals): travel-time
*minimization*, entitlement/seniority ranking, coverage-style rostering,
money-valued objectives (overtime, revenue yield), skill hierarchies, and any
form of user-defined relationship or predicate.

## 4. Objective families

Lex-priority tiers, using the existing big-M machinery
(`_compute_lex_weights` / `_compute_lex_weights_stage2`) unchanged: bottom
tier weight 1, each higher tier weight = cumulative max cost of all lower
tiers + 1, with the 2^60 overflow assertion retained.

Canonical tier order, highest first:

1. **Coverage / fulfillment** — T1 deficit. Nothing outranks placing the work.
2. **Hard preferences** — T20 resource preference, T6 soft lateness.
3. **Fairness / distribution** — T24, T23.
4. **Gaps / waste** — T21, and T22 in its separate pass.

### Per-anchor default orderings

| Anchor | Stage 1 order | Stage 2 order |
|---|---|---|
| A dispatch | `coverage_deficit`, `resource_preference`, `load_fairness` | `window_lateness`, `time_preference` — *gaps off* (T21), *venue_fit* n/a |
| B clinic | `coverage_deficit`, `resource_continuity`, `resource_preference`, `load_fairness` | `time_preference`, `job_spread`, `gap_compaction` |
| C tutoring | `coverage_deficit`, `resource_continuity`, `load_shortfall`, `load_fairness` | `job_spread` (day granularity), `time_preference`, `gap_compaction`; `venue_fit` in pass 2b |

Two properties inherited from PrepTime and worth keeping explicit: a
disabled term is *removed from the order before weight computation* (not
given weight 0), and a term with no variables is dropped so it cannot consume
a tier's big-M budget.

## 5. Draft M5 kill / pivot criteria

Drafted here while judgment is cold, per the plan; **finalized in M5**
(`plans/2026-08-22-job-family-roadmap.md` M5). Every threshold below carries a
**proposed default** so the gate is usable as written and nothing waits on a
decision; M5 may revise any of them, but it inherits a complete gate rather
than a form to fill in.

**Validation mode: proxy by default** (roadmap M5, `rules/shared.md` §R&D
Mode). The gate is the owner completing realistic end-to-end scenarios plus
scenario evals against the anchor instances. Real testers *upgrade* the gate
if any exist by then; recruiting them is an M5 goal, never a prerequisite.

Writing an honest gate that the owner both administers and passes is the hard
part, so each criterion below is chosen to be one the owner can **fail without
noticing he is failing** — that is the only property that makes proxy
validation worth anything.

**GO** — continue the year, if all hold:

1. **End-to-end completion on all three anchor instances** via the real
   product path (chat intake → configured instance → solved schedule →
   edit → live re-solve), with no hand-editing of JSON or DB rows to get
   past a step. Any such workaround is a failed criterion, logged, not
   smoothed over.
2. **Closed-library discipline held under intake pressure:** **zero**
   templates invented mid-session, and **≤1** template added afterwards under
   the one-page rigor across all three anchors *(proposed default)*. A
   post-session addition is legitimate; inventing one live means the library
   is not closed in practice, which is the doctrine failing quietly. More than
   one addition per anchor means M2's library was under-designed and M3's
   encodings are built on sand.
3. **Interactive re-solve latency holds** at the sizes in
   `anchor-domains.md`. *Proposed defaults, to be replaced by M3's measured
   bench numbers:* warm-started re-solve after a single user edit **p95 ≤ 5 s**
   (this is the live auto-resolve loop PrepTime proved, and the thing the
   product is actually selling), cold full solve **≤ 60 s** on the largest
   anchor instance (C, ~230 jobs).
4. **Edit→re-solve produces a schedule the owner keeps** rather than
   discards, across a scripted sequence of realistic mutations (emergency
   job inserted, practitioner calls in sick, room taken offline). Recorded
   per mutation as kept/discarded *before* looking at the tally.

**PIVOT** — narrow to one vertical and re-plan, if exactly one anchor reaches
GO while the others do not. The engine is fine; the three-anchor
go-to-market spread was wrong.

**KILL** — stop, if any of:

1. Expressing an anchor's core workflow requires user-composable
   constraints — the doctrine has to break for the product to work. This is
   the same red criterion as M2 Phase 4, re-run against a working system
   instead of paper.
2. The solved schedule is consistently kept only as a *starting point* that
   is then rebuilt by hand — the solver is not trusted, which is the failure
   PrepTime's beta already showed and the one the pivot must not reproduce.
3. Re-solve latency cannot be brought inside interactive budgets on any
   anchor without abandoning optimality on constraints users care about.

**Anti-gaming note, deliberately written now while nothing is at stake.**
Proxy validation has one failure mode and it is not subtle: the owner is
simultaneously author, user, and judge, and will want the result to pass.
Three specific guards, all cheap and all easy to skip later:

- **Write the scenario scripts and the pass/fail wording before running
  them** — not after seeing how the system behaves.
- **Record criterion 4's kept/discarded call per mutation as it happens**,
  since a retrospective tally is indistinguishable from a rationalization.
- **Count workarounds as failures, not as friction** (criterion 1). The
  instinct to "just fix the data quickly and carry on" is exactly how a
  product ships a workflow no outsider can complete.

The deeper limitation, stated rather than buried: proxy validation cannot
test *demand*. It can establish that the product works and that the loop is
usable; it cannot establish that anyone will pay. The original real-user gate
existed to test demand, and dropping it is a deliberate trade — appropriate
for speculative R&D, but it means a GO at M5 licenses continued engineering,
**not** evidence of a market. That question is simply deferred, and it should
be deferred knowingly.
