---
description: Land the current feature branch into dev via a PR, then pull dev back
---

# /dev — land the feature branch on dev

(Ported from `prep-time-web@816cfd05 .devin/workflows/dev.md`; PR-gated per
`rules/shared.md` §PR & Merge Protocol.)

Land the current feature branch's commits into `dev` through a pull request
— no direct push to `dev`. **DO NOT WAIT for any check. DO NOT ask the user
to check it.** Merge fire-and-forget; `main` is the only branch with a
required green check (`/main`).

## Steps

1. Identify the current branch:
```bash
git branch --show-current
```

2. Push it so the PR has something to point at:
```bash
git push origin $(git branch --show-current)
```

3. Open (or update) a PR into `dev`:
```bash
gh pr create --base dev --head $(git branch --show-current) \
  --title "$(git branch --show-current) → dev" \
  --body "Routine feature → dev sync." 2>/dev/null || \
  gh pr edit $(git branch --show-current) --base dev
```

4. Submit the merge immediately, fire-and-forget:
```bash
gh pr merge $(git branch --show-current) --auto --merge
```
(Until a required `dev` check exists — the Cloud Build PR gate is an open
M1 item — auto-merge merges immediately; that's fine.)

5. Pull `dev` back into this feature branch:
```bash
git fetch origin dev
git merge origin/dev --no-edit
```

**Done.** If a post-hoc check comes back red, fix before any `dev` → `main`
promotion, but never block landing on `dev` for it.
