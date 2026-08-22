# Recent Activity — rolling 7-day log

Read at the top of every cascade by `/architect` and `/coder`. Appended by
`/complete` (one dated bullet per wrap-up) and by the owner ad hoc. Keep
bullets to one line: date — what landed / what hurt / what's top of mind.

## Pruning policy — move, never delete

Aged-out entries are **moved to `.devin/changelog.md`**, the permanent
append-only archive. Whichever agent reads this file next prunes it:

1. Entries dated more than 7 days ago age out — **except** that the **3 most
   recent entries always stay, regardless of age**.
2. Move aged-out lines **verbatim** to the bottom of `.devin/changelog.md`
   mechanically (`sed` append + delete), never by re-emitting through the
   model.
3. **Never** write a wrap-up bullet to both files at authoring time.
4. Include the prune in whatever commit the session is already making.

## Entries

- 2026-08-22 (later) — **Process pivot + M1 closed.** Owner ratified the streamlined single-trunk loop (plan → implement near-complete → owner review → iterate → `/complete` = full tests + commit + push to `main`); the git-flow ceremony ported from prep-time-web was over-sized for a repo with no deploy target — full record in `plans/2026-08-22-m1-new-repo-bootstrap.md` §Process pivot. Changes: `rules/shared.md` §Work Loop replaces §PR & Merge Protocol; `/dev` + `/main` workflows deleted; `/plan`, `/implement`, `/fix`, `/complete` rewired (local commits on `main`, push only at `/complete`); `dev` and both `feat/*` branches merged + deleted (single `main` remains); Cloud Build triggers + `plan-time-ci` SA left **dormant** (fire only on now-optional PRs; re-activate at M4/M5, don't rebuild); the branch-protection owner action is withdrawn. M1 marked COMPLETE. Next: M2 design foundations (`plans/2026-08-22-m2-design-foundations.md`) — markdown-only, ready to `/implement`.

- 2026-08-22 — Repo bootstrapped (M1, `plans/2026-08-22-m1-new-repo-bootstrap.md`) from the prep-time-web architect session that produced the roadmap: rules (shared/architect/coder), workflows (/architect /coder /plan /implement /complete /fix /dev /main /memory), the three plan docs migrated in, minimal `pyproject.toml`. Still open from M1 Phase 3: Cloud Build PR gate (watch the two documented gotchas: dedicated SA, disable /gcbrun), `web/` SvelteKit skeleton, branch protection on `main`. Next real work: M2 design foundations (`plans/2026-08-22-m2-design-foundations.md`).
