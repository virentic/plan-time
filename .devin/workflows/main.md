---
description: Promote dev → main via a CI-gated PR
---

# /main — promote dev → main

(Ported from `prep-time-web@816cfd05 .devin/workflows/main.md`.)

`main` always trails `dev`; this workflow does exactly one thing: promote
`dev` → `main`, PR-gated. `main` is only ever updated via a PR from `dev` —
never a direct push.

**This is the ONLY workflow where the agent waits on a CI check.** Open the
PR → wait for green → merge → done. Run it end-to-end yourself. If the check
comes back red, fix on `dev` (normal feature→dev flow) and re-run; escalate
only if the fix needs a decision.

(Until the Cloud Build PR gate exists — open M1 item — substitute a full
local test run as the gate and say so in the report.)

1. Confirm `origin/dev` is current:
```bash
git fetch origin dev
git log origin/dev --oneline -3
```

2. Open (or update) the promotion PR:
```bash
gh pr create --base main --head dev \
  --title "dev → main promotion $(date +%Y-%m-%d)" \
  --body "Routine dev → main promotion." 2>/dev/null || \
  gh pr edit dev --base main
```

3. Wait for the PR check, then confirm green — do not merge red/pending:
```bash
gh pr checks dev --watch
```

4. Merge once green:
```bash
gh pr merge dev --merge
```

5. Confirm `main` moved:
```bash
git fetch origin main
git log origin/main --oneline -3
```
