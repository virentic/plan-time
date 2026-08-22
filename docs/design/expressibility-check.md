# Expressibility Reality Check

**Milestone:** M2 Phase 4 (`plans/2026-08-22-m2-design-foundations.md`)
**Verdicts:** recorded in `anchor-domains.md` §Phase 4.

Each anchor's instance is hand-translated into the v0 entity schema and the
closed template library (`schema-and-library-v0.md`) on paper. The exercise
is a falsification attempt, not a demonstration: the useful outcome is a
constraint that *fails* to express.

**Instance provenance.** The instances below are faithful reconstructions
assembled from how these businesses observably operate — published
service-window and appointment-booking conventions, licensing rules that gate
who may do which work, and the scheduling features incumbent vertical tools
advertise. This is the **intended methodology**, not a shortfall:
`rules/shared.md` §R&D Mode (owner-ratified 2026-08-22) establishes that no
practitioner contacts or real datasets are required at any milestone, and the
plan's Phase 4 explicitly accepts constructed instances.

The bar that matters is adversarial realism, not provenance — realistic scale,
messy availability windows, and the awkward quirks each domain is known for.
Lazy uniform-random sampler output would not qualify; each instance below is
deliberately over-subscribed or licence-constrained in the way its domain
actually is. What they prove: the schema is internally adequate and the family
boundary holds against a realistic reading of each domain. What they cannot
prove: that no constraint is missing — a residual absorbed by the library's
one-page extension rigor (`anchor-domains.md` §Known limitation).

## Anchor A — trades dispatch, one working day

### Entity instantiation

| Schema entity | Count | Notes |
|---|---:|---|
| `time_grid` | 48 slots | 15 min × 07:00–19:00, `n_days` = 1 |
| `resource` | 7 | 5 generalist, 1 gas-licensed, 1 apprentice |
| `job` | 22 | durations 2–16 slots |
| `venue` | 0 | none exist in this domain |
| `equipment` | 3 tags | `camera` (count 1), `jetter` (count 1), `gauges` (count 2) |
| `participant` | 22 | one customer per job (matrix D1) |
| `location` | 8 | 7 technician homes + 22 job sites → 29 nodes, 29×29 travel matrix |
| `skill` tags | 4 | `gas`, `hvac608`, `backflow`, `unsupervised` |
| pins | 0–3 | dispatcher's manual overrides |

### Constraint translation

| Real-world requirement | Template | Parameterization |
|---|---|---|
| Every job on the board gets done | T1 `job_fulfillment` | `occurrences`=1, soft with high deficit cost (a full board is often over-committed — soft is what makes the run informative rather than INFEASIBLE) |
| A tech does one job at a time | T2 | always on |
| Only the gas-licensed tech touches gas appliances | T3 `skill_match` | `required_skills`={`gas`} on 4 jobs |
| Shift windows 07:00–15:30 etc. | T4 `resource_availability` | per-resource mask |
| A 4-hour install occupies 16 contiguous slots | T5 `job_duration` | `duration`=16 |
| Promised AM/PM/appointment window | T6 `time_window` | via the customer participant's availability mask |
| No tech gets more than ~8 h and no more than 8 jobs | T7 `load_bound` | `max_weight`=32 slots, `max_jobs`=8 |
| Dispatcher's manual overrides | T8 `pins` | `resource_of_job`, `time_of_job` |
| Camera rig can't be in two places | T13 `equipment_exclusivity` | `count`=1 |
| Drive time between consecutive jobs | T12 `changeover_buffer` | `buffer_matrix` keyed on `location` pairs, `include_home`=true |
| Quote precedes the resulting install | T15 `job_precedence` | `min_gap`=0 |
| Apprentice may not work licensed jobs alone | T16 `multi_resource_job` | roles = [{`gas`}, {}] on the 4 gas jobs when the apprentice is a candidate |
| Customer with both a quote and an install isn't double-booked | T11 `participant_exclusivity` | implied |
| Requested/regular technician | T20 `resource_preference` | per-pair penalties |
| Even spread of work across techs | T24 `load_fairness` | cohort = all techs, bounded deviation |
| Techs dislike late-day starts far from home | T19 `time_preference` | per-slot penalties |

### Findings

- **All 26 matrix hard rows applicable to A express.** No requirement was
  left without a template.
- **Travel expresses as feasibility only.** T12 with a location-keyed matrix
  makes an impossible sequence impossible. It does not shorten the day's total
  drive — that is the deliberate v0 non-goal (matrix S10). Honest consequence:
  a dispatcher may look at a feasible board and see obviously silly
  routing. This is the most likely source of "the software is dumb" feedback
  at M5 and should be said out loud to practitioners rather than discovered.
- **Emergency insertion is not a constraint.** The 4–7 intra-day emergencies
  are re-solves with a warm start and pins on already-started work — the
  schema expresses them as a new instance, which is correct.
- **Grid size sanity:** X variables bounded by 7 × 22 × 48 = 7,392 before
  skill/availability pruning; `busy` 7 × 48 = 336; T12's redundant
  pair-forbidding clauses are the largest term at roughly 7 × 22 × 21 / 2
  ordered pairs × conflicting slot pairs — the one number M3 must actually
  measure rather than estimate.

**Verdict: GO, with travel-time optimization deferred.** No new template
required.

## Anchor B — clinic, one week

### Entity instantiation

| Schema entity | Count | Notes |
|---|---:|---|
| `time_grid` | 260 slots | 15 min × 07:00–20:00 × 5 days |
| `resource` | 9 | 5 physio, 3 massage, 1 Pilates |
| `job` | ~340 | 2–4 slots each |
| `venue` | 8 | 7 rooms + gym floor |
| `equipment` | 1 tag | `reformer`, count 3 |
| `participant` | ~200 | patients |
| `skill` tags | 6 | `physio`, `massage`, `pilates`, `dry_needling`, `womens_health`, `vestibular` |
| `job_group` | ~120 | care episodes |

### Constraint translation

| Real-world requirement | Template | Parameterization |
|---|---|---|
| Every booked appointment happens | T1 | hard — a booked appointment is a commitment |
| One patient at a time per practitioner | T2 | always on |
| Discipline and scope match | T3 | e.g. {`physio`,`dry_needling`} |
| Practitioner roster | T4 | per-resource mask; the roster is an input |
| 30/45/60 min appointments | T5 | `duration` 2/3/4 |
| Patient can only attend certain times | T6 | patient availability mask |
| Rough daily appointment cap | T7 | `max_jobs` per day scope |
| Front desk fixes a practitioner/time | T8 | all three pin kinds |
| One appointment per room at a time; massage needs a plinth room; one patient needs ground-floor access | T9 `venue_allocation` | `required_venue_tags` {`plinth`}, {`accessible`} |
| Rooms hold one patient | T10 `venue_capacity` | `capacity`=1 |
| Pilates class uses the gym floor **and** 3 reformers | T9 + T13 | venue = gym floor; `required_equipment` = {`reformer`:3} |
| 5–10 min room cleanup between appointments | T12 `changeover_buffer` | constant `buffer`=1 slot |
| 30 min break inside any 5-hour stretch | T14 `work_pattern_limits` | `max_consecutive`=20 slots, `min_free_per_day`=2 |
| Patient not double-booked across disciplines | T11 | implied |
| Same practitioner across a care episode | T25 → **T?** see findings | `job_group` = episode |
| Patient's repeat appointments on different days | T23 `job_spread` | `granularity`=day |
| Practitioners want contiguous days | T21 `gap_compaction` | on |
| Requested practitioner | T20 | per-pair penalties |
| Even spread of billable work | T24 | cohort per discipline |

### Findings

- **First pass exposed a gap in my own numbering, not in the library.**
  Resource continuity is matrix row S8 and is listed in
  `schema-and-library-v0.md` §2.2 as a Stage-1 template and in §4's per-anchor
  orderings as `resource_continuity` — but it has **no numbered library
  entry** among T1–T24. The library page is missing. This is a real defect in
  the Phase 3 deliverable, caught by exactly the mechanism Phase 4 exists to
  provide; it is fixed by adding the entry (§Library correction below).
- **The reformer requirement did not need a new concept.** Gym floor as
  venue + reformer as counted equipment composes cleanly. This is a direct
  vindication of matrix decision D2 (place and counted-asset kept distinct) —
  had reformers been modelled as venues, a class needing three of them would
  have required a job to occupy three venues, breaking T9's linkage equality.
- **Continuity is soft, and that matters.** A locum beats a cancellation, so
  continuity sits in the lex chain below coverage. Encoding it hard would
  make ordinary weeks INFEASIBLE.

**Verdict: GO** (after the library correction, which adds no new concept —
the template was already designed into the staging and objective sections and
merely lacked its page).

## Anchor C — tutoring center, one week

### Entity instantiation

| Schema entity | Count | Notes |
|---|---:|---|
| `time_grid` | 130 slots | 30 min × 5 days (weekday peaks + Saturday) |
| `resource` | 14 | tutors, narrow availability |
| `job` | ~230 | 2–3 slots each |
| `venue` | 10 | 6 rooms (cap 4/4/4/6/6/8) + 4 hall tables (cap 4) |
| `participant` | ~150 | students |
| `skill` tags | ~12 | subject × level |
| `job_group` | ~150 | enrolment packages |

### Constraint translation

| Real-world requirement | Template | Parameterization |
|---|---|---|
| Every enrolled session runs | T1 | soft — over-enrolment at peak is the normal state |
| Tutor teaches one group at a time | T2 | always on |
| Subject × level qualification | T3 | e.g. {`maths_ext2`} |
| Tutor availability grid | T4 | per-resource mask |
| 60/90 min sessions | T5 | `duration` 2/3 |
| Student availability (school, sport) | T6 | participant masks, intersected |
| Tutors work 4–12 h/week | T7 `load_bound` | `min_weight` **soft**, `max_weight` hard |
| Center fixes a tutor for a student | T8 | `resource_of_job` |
| Room exclusivity and capacity at peak | T9, T10 | `capacity` 4–8 |
| Groups of 2–4 at the same level | T17 `group_formation` | `capacity`=4, `key_tag`=level |
| Student not in two sessions at once | T11 | implied |
| Same tutor across the term | continuity | `job_group` = package |
| Two maths sessions on different days | T23 `job_spread` | `granularity`=day |
| Tutors won't come in for one isolated hour | T21 `gap_compaction` | on, weighted high |
| Siblings in the same/adjacent block | T18 `co_occurrence` | `tolerance`=2 slots, **soft** |
| Don't put a pair in the 8-seat room at peak | T22 `venue_fit` | pass 2b |
| Fair hours across part-time tutors | T24 | cohort = all tutors |

### Findings

- **This anchor produced the only genuine expressibility failure.** On the
  first pass, group composition had no template: the center does not hand the
  solver a roster, it hands over 150 students with levels and packages and
  expects groups to be formed. Nothing in T1–T16 or T19–T24 can decide
  participant→job membership.
- **The tempting wrong fix was rejected.** The general form of this need is
  "partition these entities into jobs such that they agree on some field" —
  a user-supplied matching predicate. That is the meta-language, and adopting
  it would have been the *red* outcome under the plan's Phase 4 criteria.
  Instead the need was met by **T17 `group_formation`**, a single hand-encoded
  template with one fixed matching key, its own solve stage (§2.4), and its
  own risk page. That is the plan's **yellow** band (≤2 new templates) and the
  band's prescribed remedy.
- **Second new template: T11 `participant_exclusivity`.** The student
  calendar is a real entity requirement, not a job attribute (matrix D1).
  Counting T11 and T17, C required exactly **2** new templates — the top of
  the yellow band, not beyond it.
- **Where C is the tightest instance:** rooms bind at peak. Mon–Thu
  16:00–20:00 is 8 slots × 10 venues = 80 venue-slots against roughly 150
  peak sessions of 2–3 slots. The reconstruction is over-subscribed at peak,
  which is why T1 is soft here. A real center resolves this with more hall
  tables or staggered start times; the schema expresses both (more venues, or
  wider participant windows) without new concepts. Worth confirming with a
  practitioner — it is the kind of detail a reconstruction gets wrong.

**Verdict: YELLOW → GO**, per the plan's yellow-band remedy (≤2 new
templates, added with one-page rigor).

## Library correction (from Anchor B)

`schema-and-library-v0.md` §3 must gain the missing page. Added as **T25**
rather than renumbering, so that references written elsewhere stay valid:

### T25 `resource_continuity`

- **Semantics:** all jobs sharing a `job_group` should be assigned the same
  resource.
- **Formal:** for group g and each resource r, a boolean `uses[g,r]` with
  x[j,r] ≤ uses[g,r] for every j ∈ g; minimize Σ_{g,r} uses[g,r] (equivalently
  penalize each distinct resource beyond the first). Hard variant:
  Σ_r uses[g,r] = 1.
- **Params:** `job_group` key, `enforcement` (hard|soft), `weight`.
- **CP-SAT:** **NEW.** Stage 1. Cheap in variables (groups × candidate
  resources) and a plain linear objective.
- **Anchors:** B (care episode), C (term-long tutor relationship).
- **Risk:** it couples Stage-1 decisions that were previously independent per
  job, which can weaken Stage 1's own bound proof — the same mechanism behind
  PrepTime's Stage-2 stall, one stage earlier. Mitigation: default to **soft**
  (both anchors want soft anyway — a locum beats a cancellation, a tutor
  swap beats no session), and place it below coverage in the lex chain so it
  can never cause infeasibility.

## Cross-anchor summary

| | A dispatch | B clinic | C tutoring |
|---|:-:|:-:|:-:|
| Expressed fully | yes | yes | yes (after T11, T17) |
| New templates needed | 0 | 0 | 2 |
| Requirements deferred out of v0 | travel-time minimization | — | — |
| Meta-language-shaped need in the **core** workflow | no | no | **no** (T17 replaced it) |
| Templates used | 15 | 16 | 15 |
| Templates unused by any anchor | — | — | — |

Every one of the 25 templates is used by at least one anchor, and every
anchor uses at least 15. No template exists speculatively, and no anchor
needed a private escape hatch.

**The red criterion was not triggered.** The family boundary — jobs needing a
time, a qualified resource, and optionally a place, equipment, or
participants — held against all three anchors' core workflows. M3 is
unblocked, subject to the verdict caveat in `anchor-domains.md`.
