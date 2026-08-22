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

- 2026-08-22 — Repo bootstrapped (M1, `plans/2026-08-22-m1-new-repo-bootstrap.md`) from the prep-time-web architect session that produced the roadmap: rules (shared/architect/coder), workflows (/architect /coder /plan /implement /complete /fix /dev /main /memory), the three plan docs migrated in, minimal `pyproject.toml`. Still open from M1 Phase 3: Cloud Build PR gate (watch the two documented gotchas: dedicated SA, disable /gcbrun), `web/` SvelteKit skeleton, branch protection on `main`. Next real work: M2 design foundations (`plans/2026-08-22-m2-design-foundations.md`).
