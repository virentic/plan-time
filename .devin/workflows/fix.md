---
description: Execute a debug plan under plans/debug/ — reproduce red, apply the minimal root-cause fix, verify green, commit.
---

# /fix — implement a debug plan

(Ported from `prep-time-web@816cfd05 .devin/workflows/fix.md`.)

Use this when the user points you at a `plans/debug/*.md` file (or a
just-written diagnosis) and says "fix it," "go," or equivalent. The debug
plan is the source of truth. Lighter than `/implement`, same verification
bar: **you are QA, not the user.**

## Steps

### 1. Read the debug plan end-to-end
Confirm the **root cause** and **touched files** before editing. If the plan
has no file:line root cause, stop and diagnose first — do not fix blind.

### 2. Reproduce RED first (non-negotiable)
Write the failing check from the plan's *Plan to reproduce* and **run it** —
confirm it fails for the stated reason. A fix without a red repro is
unverifiable. Prefer a fast unit/integration test.

### 3. Apply the minimal root-cause fix
Smallest upstream change that kills the cause; no opportunistic refactors.
No commented-out code, no TODO markers.

### 4. Verify GREEN — you observe it, not the user
- The repro from §2 now passes.
- Run the affected suites and **paste output**.
- For runtime behavior, boot the app and observe the fix.
- Keep the regression test committed so the bug stays dead.

### 5. Update the debug plan (living doc)
- Flip `**Status:**` to `FIXED (commit <hash>)`.
- Check off *Acceptance / verification* boxes with inline citations.

### 6. Commit (locally, on `main` — push belongs to `/complete`)
// turbo
1. `git branch --show-current` first.
2. Check `git status` for foreign changes before staging.
3. `git add <fix files> <test files> plans/debug/<file>`.
4. `git commit -m 'fix(<slug>): <root-cause one-liner>'` (multi-line bodies
   via `git commit -F scratch/<date>-msg.txt`).
5. No push unless the owner has accepted the fix (§Work Loop — push on
   "complete" or explicit request).

### 7. Report back
Root cause + one-line fix; repro test name (red→green) + suites run;
commit hash + branch; **Next step:** any follow-ups surfaced.

## Anti-patterns

- ❌ Fixing before reproducing red.
- ❌ Patching the symptom downstream when the plan names an upstream cause.
- ❌ "It compiles" / "the test exists" as proof — run it, paste output.
- ❌ Deleting or weakening an existing test to make the suite pass.
- ❌ Leaving the debug plan's status/acceptance boxes stale.
