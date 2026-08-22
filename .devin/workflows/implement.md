---
description: Execute a planning document under plans/ phase-by-phase with feature-scoped tests, then hand back for human verification; full suites + push happen in /complete
---

# /implement — execute a planning document

(Ported from `prep-time-web@816cfd05 .devin/workflows/implement.md`,
PrepTime invariants stripped; the process discipline is unchanged.)

Use this when the user points at a plan under `plans/` and says "implement,"
"build," "go," or equivalent. The plan is the source of truth.

**Division of labour:** `/implement` builds and verifies each phase with
*feature-scoped* tests only, then stops for human acceptance. `/complete`
(invoked by the user after they verify) owns the full test suites,
regression fixes, DoD sweep, and push.

---

## Default scope: the whole plan

Unless the user names specific phases, implement **every unchecked phase**,
top to bottom, without pausing between phases. The only reasons to stop
mid-plan:

1. A **major** design deviation (see §4) — explain, propose, wait.
2. A blocking external dependency (auth failure, outage, missing credential).
3. The user explicitly asked to pause.

## No owner follow-ups — and no owner-waiting either

"Done" means **100% done**. A plan with an "owner needs to do X" line is NOT
done. But (`rules/shared.md` §R&D Mode) **almost nothing actually requires
the owner**:

- Missing real-world context (contacts, real data, domain facts, taste
  calls with a reasonable default) → **assume, document in the artifact,
  keep working**. Batch these for the owner's review checkpoint.
- Only hard access blockers (admin permissions, console-only UI,
  credentials) justify stopping — surface those immediately as a blocking
  request, and while waiting, **continue with every phase/task that
  doesn't depend on it**. Idling a session against an absent owner is a
  failure mode.

---

## Steps

### 1. Read the plan completely before touching code

- **"Implement" means reviewed and accepted** — including every proposed
  default in §Open questions. Flip the plan's `Status:` accordingly in the
  first phase's commit. Only stop to ask if an open question has **no**
  proposed default.
- Read end-to-end — acceptance criteria, non-goals, risks.
- `git fetch origin && git merge-base --is-ancestor origin/main HEAD` — if
  it fails, `git merge origin/main --no-edit` before running any suite.
- Confirm you're on `main` (`rules/shared.md` §Work Loop — single trunk;
  a session branch only for a risky, discardable experiment).
- Skim linked plans for cross-plan dependencies.

### 2. Set up the implementation artifact directory

Create `implementations/<plan-basename>/`. File as you go: per-phase notes,
test-output transcripts too large for chat, throwaway verification scripts,
and acceptance-criterion traceability (each bullet → the artifact proving
it). The plan shows *what* was done; this directory shows *how it was
verified*.

### 3. Phase loop — repeat per phase

1. **Announce** the phase. One line.
2. **Implement** the deliverables. `uv` only for Python; doctrine guardrails
   in `rules/coder.md` apply.
3. **Write and run feature-scoped tests** covering what this phase built —
   and run *only those*. Full suites belong to `/complete`.
4. **Verify each acceptance criterion explicitly** with a traceable
   artifact: test output, a file under `implementations/<plan>/`, a commit
   hash. You are QA — run the thing and observe; only pure visual judgement
   may be left to the user.
5. **Commit locally** (no push — push happens in `/complete`):
   `git branch --show-current` first; multi-line bodies via
   `git commit -F scratch/<date>-msg.txt`.
6. **Update the plan in the same commit**: flip the checkbox, mark the
   heading `✅ … — DONE (commit <hash>)`, flip satisfied DoD items with
   citations, note surprises.
7. **Report progress** (2–4 lines) and immediately start the next phase.

### 4. Major-deviation protocol

If the plan's design is structurally wrong (not "rename a helper"):
1. Stop coding.
2. Write up: what the plan says, what you discovered, why it doesn't work,
   1–2 alternatives with trade-offs.
3. Commit safe partial work with a clear message noting the pause.
4. Wait for user confirmation.

Minor adjustments don't trigger this — implement and note the variance in
the phase artifact.

### 5. Hand back for human verification

1. Post a short handoff: what shipped per phase (commits), **exact steps for
   the user to try it** (under a minute), which feature-scoped tests passed,
   what's deferred to `/complete` (full suites, DoD sweep, push — nothing
   else).
2. **Stop.** Do not run full suites, push, or mark the plan `COMPLETE`.
3. If the user reports issues: fix, feature-scoped test, commit, hand back
   again.

---

## Guardrails (do not skip)

- **Terminal hygiene** (`rules/shared.md`): no multi-line shell commands —
  script under `scratch/`; `--max-time 30` on `curl`.
- **Git hygiene:** `git branch --show-current` before any push; check
  `git status` for foreign edits before `git add -A`; never `cd` in a
  run-command — use the Cwd parameter.
- **Long-running local jobs:** wrap in `caffeinate -i`.
- **Data destruction** (`rules/shared.md` §Never Destroy Data): confirm
  safety, state what would be lost, ask if in doubt.

## Anti-patterns

- ❌ Stopping after one phase to ask permission to continue.
- ❌ Claiming a phase done without verifying every acceptance bullet.
- ❌ Running full suites during the phase loop — that's `/complete`'s job.
- ❌ Pushing or marking `COMPLETE` from `/implement`.
- ❌ "It compiles" / "the test file exists" as proof — run it, cite output.
- ❌ Reporting complete while any "owner needs to do X" item exists.
- ❌ Keeping the audit trail in chat scrollback instead of
  `implementations/<plan>/`.
