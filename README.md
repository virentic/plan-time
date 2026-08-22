# plan-time

An abstracted job/appointment-family scheduling product: jobs need a time
window + a qualified resource + optionally a place/equipment; the product
delivers a spreadsheet-like **live auto-resolve** experience on top of a
CP-SAT solver core.

Sibling of [`virentic/prep-time`](https://github.com/virentic/prep-time)
(PrepTime, the school-timetabling product this generalizes from) and
[`virentic/prep-time-research`](https://github.com/virentic/prep-time-research)
(parked GNN/NCO research). This repo is **fresh, not a fork**: modules are
ported deliberately from `prep-time-web` with provenance headers
(`Ported from prep-time-web@<sha> <path>`), so the abstract schema is
designed clean rather than renamed in place.

## Where to start

- `plans/2026-08-22-job-family-roadmap.md` — the strategy and milestone
  roadmap (M1–M6), including the abstraction doctrine: **abstract the
  nouns, not the constraint semantics** — a closed, curated constraint
  template library; never a user-composable constraint meta-language.
- `plans/` — one plan doc per milestone.
- `rules/` — agent roles and shared invariants.
- `.devin/workflows/` — slash-command workflows (`/architect`, `/coder`,
  `/plan`, `/implement`, `/complete`, ...).

## Stack

Same baseline as `prep-time-web` (roadmap decision D3): SvelteKit + SQLite
web app; `uv`-managed Python solver subprocess running OR-Tools CP-SAT.
