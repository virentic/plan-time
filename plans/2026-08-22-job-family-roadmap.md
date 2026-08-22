# Roadmap: plan-time — Abstracted Job/Appointment Scheduling Product

**Status:** ACTIVE (owner ratified decisions 2026-08-22)
**Home:** this repo (`virentic/plan-time`); authored in `prep-time-web`
(@816cfd05) and migrated here at M1. This file is the roadmap; each
milestone gets its own plan doc (≤4 weeks each per `rules/shared.md`
§Plans).

## Milestones

- [x] M1: New repo bootstrap (`plans/2026-08-22-m1-new-repo-bootstrap.md`)
      — COMPLETE 2026-08-22 (`61db3cb`)
- [x] M2: Design foundations — anchor domains, abstract schema, constraint
      library v0 (`plans/2026-08-22-m2-design-foundations.md`) — COMPLETE
      2026-08-22 (`87ce7ae`, `e192c66`). Verdict: **GO**, family boundary
      intact; `docs/design/` holds the 10-entity schema and the closed
      25-template library
- [ ] M3: Solver core — job-family model builder + solver infra port + bench
- [ ] M4: Product shell — chassis port, entity-agnostic UI core, live
      auto-resolve loop
- [ ] M5: Vertical skin #1 + chat-intake configurator + validation
      gate (**go/kill checkpoint** — proxy validation by default, real
      users if any exist by then)
- [ ] M6: Reoptimization hardening (warm-start + fix-and-optimize LNS) +
      vertical skin #2 decision + PrepTime convergence decision

## Strategic context (decisions from 2026-08-22 architect session)

1. **PrepTime verdict:** the live auto-resolve UX is proven and unique, but
   the school vertical has a structurally bad learning loop (1–2 solve events
   per customer per year) and weak beta engagement. PrepTime stays as-is
   (owner-maintained as needed); its upkeep is out of scope for this
   roadmap. It remains the reference deployment and warm-start test bed.
2. **GNN program verdict:** internal results (1.3–2.0× in-dist, OOS
   inversion) match the field-wide ceiling; the measured 15.6×
   previous-solution warm-start win supersedes it. ML stays parked in
   `prep-time-research`; the product path is classical reoptimization.
3. **New direction:** an abstracted scheduling product bounded to the
   **job/appointment family** — jobs need a time window + a qualified
   resource + optionally a place/equipment. NOT free-form "schedule
   anything"; NOT coverage-style shift rostering (different variable
   structure, Timefold's best-served territory).
4. **Abstraction doctrine:** *abstract the nouns, not the constraint
   semantics.* Generic entity schema (resources, jobs, venues, skills) over a
   **closed, curated library of constraint templates**, each hand-encoded for
   CP-SAT. Adding a domain = selecting/parameterizing templates + a
   vocabulary skin. A user-composable constraint meta-language is explicitly
   and permanently out of scope — that layer is where generic planning
   products die.
5. **Go-to-market doctrine:** abstract engine, **vertical presentation**.
   Nobody buys "an abstract scheduler"; landing pages, templates, and chat
   intake present as the-clinic-scheduler / the-dispatch-board. Chat's role
   is a *configurator* mapping user vocabulary onto the closed template
   library — never a model synthesizer (autoformulation's silent-failure
   mode).
6. **Discipline mechanism:** rule-of-three *inside* the family — the schema
   and template library are designed on paper against three concrete anchor
   use cases simultaneously (M2) before any code (M3+).

## What carries over from prep-time-web (measured 2026-08-22)

| Layer | Size | Transfer mode |
|---|---|---|
| Web platform chassis (auth, projects, mutate→solve loop, runs history, undo, SQLite+migrations, deploy/CD, test harness) | ~67k lines | Port modules deliberately (M4) |
| Solver infrastructure (subprocess bridge, lex-priority objective machinery, `solver_hints.py` warm-start, router/packs proto-taxonomy, bench harness) | ~2–3k lines | Port near-verbatim (M3) |
| School model builder (`problem.py`, `solver.py` semantics) | ~1.5–2k lines | Patterns/expertise only; new sibling model builder (M3) |
| CP-SAT encoding lessons (bound-proof stalls, sparse-var trap, hint coverage cliff, `repair_hint` harm) | experiment logs | Directly reusable knowledge |

## Budget frame

Owner budget: $100–200k over 12 months. This roadmap is engineering-shaped,
not research-shaped: no GPU spend, no commercial solver licenses (CP-SAT
stays; it won the MiniZinc Challenge 2025 across all categories and is the
right engine for this family). Primary costs: owner time, existing ~$50/mo
infra, plus a second small VM once the new product deploys (M4+). The M5
validation gate exists so that the decision to spend the year is made on
evidence, not momentum — proxy evidence (owner-as-user, scenario evals)
counts; recruiting real testers is an M5 goal, never a prerequisite
(`rules/shared.md` §R&D Mode).

## Repo topology decision

- `prep-time-web` — PrepTime. Stays; owner-maintained as needed.
- `prep-time-research` — GNN/NCO research, parked. Stays, unrelated.
- **`plan-time` (new, M1)** — the abstracted product. Fresh repo, not a wholesale
  fork: a fork drags 67k lines of school-flavored UI that we specifically
  decided not to rename in place. Modules are ported deliberately in M3/M4.
  (Full trade-off analysis in the M1 plan.)

## Owner decisions (2026-08-22)

1. **Name:** `plan-time` — mirrors prep-time, more abstract. Repo:
   `virentic/plan-time`.
2. **Repo strategy:** fresh repo with deliberate module ports (not a
   wholesale fork) — ratified.
3. **Anchor verticals:** trades dispatch, clinic/therapist appointments,
   tutoring center — accepted; chosen for schema spread, not market
   access (§R&D Mode — no contacts required).
4. **PrepTime upkeep:** handled by the owner outside this roadmap; no SLA
   or maintenance policy is part of this effort.

## Milestone sketches (M3–M6, to be planned when reached)

- **M3 (solver core):** starts from M2's outputs — implement constraint
  library v0 (`docs/design/schema-and-library-v0.md`, 25 templates) and work
  the NEW encodings in the risk order given in `constraint-matrix.md`
  §Transfer measurement (`changeover_buffer` first — weak LP bound, the shape
  that stalled PrepTime's Stage 2). The bench must also settle two M2
  decisions deliberately left to data: uniform grid vs. interval variables
  (matrix D3) and the Anchor A feedback loop's iteration distribution
  (schema doc §2.3). Then: port `solver_bridge`/`assignment_bridge` pattern,
  lex machinery, `solver_hints.py`; write `job_problem.py` model builder
  implementing constraint library v0; sampler + bench harness for the three
  anchors; acceptance: all three anchor instance sets solve OPTIMAL/FEASIBLE
  within interactive budgets, warm-start speedup reproduced on the new model.
- **M4 (product shell):** port chassis modules; entity-agnostic UI core
  (calendar/board grid, resource list, constraint chips, runs page);
  mutate→auto-resolve loop wired end to end. Acceptance: a schedule is
  editable with live re-solve on anchor #1 data.
- **M5 (validation gate):** vertical skin #1, chat-intake configurator
  (closed-library mapping only), validated by proxy by default — the owner
  completing realistic end-to-end scenarios + scenario evals against the
  anchor instances; real testers upgrade the gate if any exist by then
  (recruiting them is an M5 goal, not a prerequisite). **Pre-written
  kill/pivot criteria** (drafted in M2, finalized here). This is the
  checkpoint that decides the rest of the year.
- **M6 (hardening + expansion):** fix-and-optimize LNS around user edits;
  second vertical skin; decide whether PrepTime is re-implemented as a
  configuration of the new engine or stays frozen.
