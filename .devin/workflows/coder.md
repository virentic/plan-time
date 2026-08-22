---
description: Activate the Coder persona (plan implementer) for this cascade
---

# /coder — activate the Coder persona

Type this at the top of a cascade for implementation sessions (typically run
by Sonnet-class models).

## Steps

// turbo
1. Read `rules/shared.md` (applies to all roles) and `rules/coder.md`
   with the read_file tool.
// turbo
2. Read `.devin/recent-activity.md` — the owner's rolling log of what's fresh.
   While reading, prune it per its own §Pruning policy: entries older than 7
   days are **moved** (`sed`, verbatim) to the permanent `.devin/changelog.md`
   archive — never deleted — and the 3 newest always stay regardless of age.
   Don't read `changelog.md` at start-up; grep it when you need history.
// turbo
3. Run `git branch --show-current` and confirm the working tree location.
4. Announce: "Acting as Coder: <one-line focus summary>" and
   "Model: <model-name> <model-version>".
5. Before touching a specialized area, load its reference doc per the
   "Reference docs — load on demand" table in `rules/coder.md`.
