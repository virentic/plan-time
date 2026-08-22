# M1: New Repo Bootstrap (roadmap: 2026-08-22-job-family-roadmap.md)

**Status:** IN PROGRESS — Phases 1, 2, 4 done; Phase 3 partially done
(remaining: CI PR gate, `web/` skeleton, branch protection)
**Effort:** ~1 week (mostly scaffolding; heavy porting is M3/M4)

- [x] Phase 1: Decisions (owner + architect)
- [x] Phase 2: Repo creation & access (owner created `virentic/plan-time`,
      Semper Surf access verified by the bootstrap push, 2026-08-22)
- [ ] Phase 3: Scaffold — rules/workflows/skeleton DONE (bootstrap commit);
      **remaining: Cloud Build PR-gate CI, `web/` SvelteKit skeleton,
      `main` branch protection**
- [x] Phase 4: Migrate roadmap + plans; wire agent conventions (this
      bootstrap commit + tombstones in `prep-time-web`)

## Goal

A new, empty-but-operational repository that agents can work in with the
same conventions as `prep-time-web` (rules, workflows, PR protocol, CI),
ready to receive M2 design docs and M3+ code. Explicitly NOT in scope:
porting any application or solver code.

## Phase 1: Decisions — RESOLVED (owner, 2026-08-22)

**D1 — Repo name / product codename.** **`plan-time`** — mirrors
prep-time, more abstract. Repo: `virentic/plan-time`.

**D2 — Fresh repo vs. wholesale fork of `prep-time-web`.**
**Fresh repo, deliberate module ports** — ratified. Rationale kept for the
record:
- Fork pros: full git history for ported files; chassis arrives working.
- Fork cons: carries ~67k lines of school-flavored UI we decided not to
  rename in place (2026-08-22 session); every school concept lingering in
  the tree becomes skeleton-drag on the abstract design; a filter-repo trim
  of this magnitude is a bigger job than re-porting (Move 2 precedent:
  2218→413 commits took a full phase and still missed 3 boundary files
  caught only by tests).
- Fresh pros: the abstract schema is designed clean (the entire point of
  the pivot); ports are reviewed at the moment of entry; repo stays legible.
- Provenance note: ported files get a header comment
  `Ported from prep-time-web@<sha> path/to/file` — history remains greppable
  in the source repo.

**D3 — Language/framework baseline.** Same stack as `prep-time-web`
(SvelteKit + SQLite web app; `uv`-managed Python solver subprocess) — the
chassis and solver-infra ports in M3/M4 depend on stack identity, and
there is no product reason to change it. (Accepted by default with the
2026-08-22 ratification.)

## Phase 2: Repo creation & access (owner actions — cannot be done by agents)

1. Create `virentic/plan-time` on GitHub (private).
2. Add the repo to the **Semper Surf GitHub App installation** (same gate as
   the Move 2 extraction; agents cannot push until this is done).
3. Confirm default branch `main`; agents will set up `dev` + `feat/*` per
   the PR protocol.

Acceptance: an agent in the new repo can `git push` a trivial commit to a
`feat/*` branch and open a PR via `gh` under the Semper Surf identity.

## Phase 3: Scaffold

File impact (all in the new repo):
- `.windsurfrules` — single-role to start (architect/coder split can come
  later): adapt from `prep-time-research`'s single-role rules, pointing at
  a local `rules/` dir seeded from `prep-time-web/rules/shared.md` (drop
  PrepTime-specific invariants: schema-change/live-beta-data, web
  invariants; keep: plans discipline, multi-line-text rule, commit
  frequency, PR protocol, git identity, worktree isolation).
- `.devin/recent-activity.md` + `.devin/changelog.md` — same rolling-log
  pattern, fresh.
- Workflows: port `/plan`, `/complete`, `/implement` equivalents from
  `prep-time-web/.devin/workflows/` (or `.windsurf/workflows/`), trimmed of
  PrepTime references.
- `plans/`, `scratch/` (gitignored), `docs/` — empty skeletons.
- `pyproject.toml` (uv, `ortools` only — mirroring the post-hardening lean
  serving deps) + `web/` SvelteKit skeleton (`npm create`, no app code).
- CI: Cloud Build PR trigger running lint + placeholder test, mirroring
  `prep-time-web-pr-gate-dev`. **Known gotchas from the Move 2 extraction
  (both documented in `prep-time-research`): the legacy default Cloud Build
  SA is rejected under this GCP project's IAM policy (use the dedicated SA),
  and the default `/gcbrun` comment-approval gate can never be satisfied by
  our own GitHub-App-identity commits (disable it).**
- Branch model: `main` + `dev` created; docs-only fast-path in CI config.

Dependency order: rules/workflows before CI (CI config references test
commands); CI before Phase 4 (plans land via PR).

Test strategy: open a docs-only PR and a code-touching PR; verify the
fast-path and the full gate respectively; verify `gh pr merge --auto`
works under the App identity.

## Phase 4: Migrate roadmap + plans

- Move `2026-08-22-job-family-roadmap.md`, this file, and the M2 plan from
  `prep-time-web/plans/` into `<new-repo>/plans/` (git mv semantics don't
  cross repos: copy there, then a follow-up PR in `prep-time-web` replaces
  each with a one-line tombstone pointing at the new home).
- Add a pointer entry to `prep-time-web/.devin/recent-activity.md`.

Acceptance: roadmap lives in the new repo; `prep-time-web` retains
tombstones; both changes landed via PR per protocol.

## Out of scope

- Any application/solver code porting (M3/M4).
- Design work (M2).
- Deployment/VM provisioning (M4+; no infra cost until then).

## Invariants touched

- PR & Merge Protocol, Git Identity (`rules/shared.md`) — replicated, not
  modified.
- Worktree isolation — the new repo gets its own workspace; no
  cross-worktree commands.
