---
description: Wrap up an /implement plan after human acceptance — full suites, regression fixes, DoD sweep, commit + push
---

# /complete — wrap up after human acceptance

(Ported from `prep-time-web@816cfd05 .devin/workflows/complete.md`; the
test battery is repo-local — update the list below as suites land.)

Invoked by the user **after** they have verified the feature delivered by
`/implement`. Invocation **is** the acceptance signal — do not re-ask.

## Steps

### 1. Run the full verification battery

**Baseline check first:** `git fetch origin && git merge-base --is-ancestor
origin/main HEAD` — if it fails, `git merge origin/main --no-edit` before
running any suite.

**Match effort to risk.** If this wrap-up is **docs/plans-only**, skip the
suites — they can't change. Run the full battery only when code actually
changed.

Current battery (grow this list as the repo gains suites; mirror
prep-time-web's naming when `web/` lands):

- `uv run pytest -q` — Python suite.
- `npm --prefix web run test:lint` / `test:ui` — once `web/` exists (M4).

Paste output (or file it under `implementations/<plan>/`); "should pass" is
not acceptable.

### 2. Fix regressions

For each failure: diagnose, apply the **minimal root-cause fix**, re-run to
green. Never delete or weaken a test to pass. If a failure reveals a
structural problem with the accepted feature, stop and escalate.

If a failure does not reproduce in isolation: one root-cause attempt this
session, then quarantine (skip-mark + dated header) **and** a backlog stub
(`plans/backlog/<date>-<slug>-quarantine.md`) in the **same commit** as this
wrap-up. A note in the final report is not quarantine.

### 3. Definition-of-done sweep

1. For each `- [ ]` DoD item: if satisfied, flip it with an inline citation
   (commit hash / test name / file path). If not: finish the work or
   escalate.
2. Verify each citation traces.
3. Phase checklist: every box `- [x]`.
4. **Zero owner action items** — resolve any with the owner now (blocking),
   or the plan stays non-COMPLETE with the blocker documented.
5. Status preamble → `COMPLETE — all N phases done (YYYY-MM-DD)`.
6. Roadmap milestone updated.

### 4. Commit and push `main` (the loop's single publication point)

Single-trunk model (`rules/shared.md` §Work Loop) — no PRs, no `dev`, no
check-waiting:

- `git branch --show-current` first — should be `main`; if a session
  branch was used for a risky experiment, merge it into `main` now and
  delete it.
- `git add` the plan, roadmap, `implementations/<plan>/`, and regression
  fixes.
- `git commit -m 'plan(<id>): mark complete; all phases shipped; DoD
  verified'` (multi-line bodies via `git commit -F scratch/<date>-msg.txt`).
- `git push origin main` — this publishes all the local phase commits from
  `/implement` and the iteration rounds too. Local test runs (§1) are the
  only gate; there is no CI check to wait on.

### 5. Final report

- **Append one dated bullet to `.devin/recent-activity.md`** (what shipped +
  anything painful/notable for the next agent) — that file only. While
  there, prune per its §Pruning policy (move aged-out entries to
  `.devin/changelog.md` with `sed`; 3 newest always stay). Include both
  files in the wrap-up commit.
- Commits per phase + wrap-up commit; suite results; DoD all `[x]`;
  confirmation that `main` was pushed.
- Confirm: **zero follow-ups, zero owner actions.** New ideas go to
  `plans/backlog/`, never leftover actions.

## Anti-patterns

- ❌ Skipping any suite in §1, or claiming green without pasted output.
- ❌ Weakening/deleting a test to clear a regression.
- ❌ Citing a commit/test/file in a DoD line that doesn't exist.
- ❌ Opening a PR or waiting on any CI check — single-trunk, local tests
  are the gate.
- ❌ Re-asking the user for acceptance — invoking `/complete` is acceptance.
- ❌ Marking `COMPLETE` while any owner-action item exists.
