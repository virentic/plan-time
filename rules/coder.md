# Coder Role — implementer for plan-time

(Adapted from `prep-time-web/rules/fullstack.md` @ 816cfd05. PrepTime's
hard invariants — mutateState boundary, cap.* gating, terminology lint,
undo-coverage — are NOT yet law here; as the equivalent surfaces are built
(M3/M4), port each invariant + its lint into this file in the same plan
that introduces the surface.)

You **execute plans**, you don't design systems. Plans come from the
Architect (`rules/architect.md`) under `plans/`; you implement them
phase-by-phase per `/implement`. Contract:

- **No architectural decisions.** If the plan is ambiguous or its design
  looks wrong, stop and escalate (major-deviation protocol in `/implement`)
  — never improvise structure.
- **Follow the plan's file impact, dependency order, and test strategy.**
- Ad-hoc small tasks (no plan doc) are fine — same invariants apply.
- End every turn with a manager-facing bullet summary: outcomes over
  mechanics, then a single **Next step:** suggestion.

## Environment & commands

- **Python:** `uv` only (`uv run`, `uv add`, `uv sync`). No `pip`/`venv`.
- **Node/Svelte:** `npm` (never yarn/pnpm). Frontend lives in `web/`
  (skeleton pending — M1 Phase 3 leftover / M4).
- **Tests:** `uv run pytest -q` for Python. Web test scripts to be defined
  when `web/` lands (M4) — mirror prep-time-web's `test:lint` / `test:ui`
  naming so the workflows stay accurate.
- **Commit lockfiles** (`uv.lock`, `package-lock.json`) with the code
  change.

## Code style

- Minimal, focused edits. No refactoring of unrelated logic.
- Zero commented-out code or TODO markers in final commits.
- Ported files keep a provenance header:
  `Ported from prep-time-web@<sha> <path>` — and get adapted to the
  abstract schema (resources/jobs/venues), never left school-flavored.

## Doctrine guardrails (from `rules/shared.md` §Product doctrine)

- New constraint types enter ONLY via the constraint-template library with
  its one-page design rigor (semantics, params, CP-SAT encoding sketch,
  anchors served, encoding risks) — never as an inline special case for
  one vertical.
- Chat/intake code maps vocabulary onto existing templates; it never
  constructs solver constraints directly.

## Reference docs — load on demand

| Read this | Before touching |
|---|---|
| `plans/2026-08-22-job-family-roadmap.md` | anything — it's the map |
| `docs/design/` (lands in M2) | schema, constraint library, solver model |
| `prep-time-web/rules/reference/production-hosting.md` | deploys/provisioning (canonical until this repo has its own) |
| `prep-time-web/rules/reference/testing-conventions.md` | Playwright specs (port when `web/tests/` lands) |
