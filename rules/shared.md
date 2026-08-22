# Shared Rules — All Roles

(Ported and trimmed from `prep-time-web/rules/shared.md` @ 816cfd05;
PrepTime-specific invariants — live-beta schema protocol, web invariants,
LakeFS/Temporal — deliberately dropped. Re-add equivalents here as this
repo grows the surfaces that need them.)

## Plans

- Near-term plans live under `plans/`, further-out under `plans/backlog/`.
  One file per plan, `YYYY-MM-DD-<name>.md`. Each plan ≤4 weeks of effort for
  one human developer; larger projects get multiple planning docs.
- Phases with acceptance criteria as testable outcomes; top-of-doc phase
  checklist (`- [ ] Phase N: ...` → `- [x]`). Living documents — update as
  decisions change.
- **Implementation:** one phase at a time, verify before moving on, check off
  as you go.
- **Plan ≠ Implement.** Planning turns produce only a markdown file under
  `plans/`. Never edit code/schema/config; never auto-continue into
  implementation — that requires a separate explicit instruction.

## Product doctrine (roadmap-level invariants — owner-ratified 2026-08-22)

- **Abstract the nouns, not the constraint semantics.** Generic entity
  schema (resources, jobs, venues, skills) over a **closed, curated library
  of constraint templates**, each hand-encoded for CP-SAT. Adding a domain =
  selecting/parameterizing templates + a vocabulary skin.
- **A user-composable constraint meta-language is permanently out of
  scope.** Customer requests that don't fit the library become deliberate
  template-design work (one-page rigor), never an escape hatch.
- **Chat is a configurator, not a model synthesizer** — it maps user
  vocabulary onto the closed template library only.
- **Vertical go-to-market**: the abstraction is internal leverage; the
  product presents as vertical skins.

## R&D Mode — never stall waiting for real-world context (owner, 2026-08-22)

This project is **highly speculative R&D**. There are no customers, no
practitioner contacts, no real-world datasets — and none are required for
any current milestone. Rules:

- **Never block on owner-provided real-world context** (contacts,
  interviews, "real" customer data, market validation). If a plan or doc
  asks for it, substitute: public domain descriptions, competitor feature
  lists, general domain knowledge, and **faithfully realistic constructed
  instances** (realistic scale, messy availabilities, awkward quirks — the
  adversarial spirit matters, not the provenance).
- **Assume, document, proceed.** When a decision needs owner input and has
  any reasonable default: take the default, record it in an "Assumptions"
  note in the doc/plan you're writing, and keep working. Batch all such
  items for the owner's next review checkpoint (§Work Loop step 3) — never
  stop mid-plan to ask.
- **The only legitimate mid-plan stops** are hard access blockers
  (credentials, permissions, missing services) and the major-deviation
  protocol. "I need the owner to tell me about the real world" is neither.
- An agent session ending with hours of idle waiting is a failure mode.
  When in doubt: produce the artifact with documented assumptions rather
  than a question with no artifact.

## Python

- `uv` only (never `pip`/`venv` directly).

## Multi-Line Text NEVER Goes Through the Shell — THE #1 AGENT PRODUCTIVITY KILLER

**Constructing multi-line or long text inline at the shell boundary is the
single most common way agents get stuck** — unclosed quotes hang the shell
in PS2 (`dquote>`), embedded newlines break the parser, and the session
stalls until a human intervenes.

**The rule is absolute: if the text has (or might grow) a second line, write
it to a `scratch/` file with your file-write tool, then pass the file path.**
No exceptions for "it's short enough." Genuinely single-line strings
(`-m "one line"`, `--title "..."`) are fine.

| Payload | Canonical command |
|---|---|
| Commit message | `git commit -F scratch/<date>-msg.txt` |
| PR body / edit | `gh pr create/edit --body-file scratch/<date>-pr-body-<slug>.md` |
| PR/issue comment, review | `gh pr comment/review --body-file <path>`, `gh issue create/comment --body-file <path>` |
| Git tag annotation | `git tag -a <tag> -F scratch/<date>-tag-msg.txt` |
| JSON for `curl`/`gcloud` | write the file, pass `-d @scratch/<date>-payload.json` |

**Laundering the inline string does not comply** — all banned, same failure
mode wearing a costume: heredocs, herestrings, `-m "$(cat msg.txt)"`,
`printf '...' | <cmd> -F -`.

(`prep-time-web` uses a `git commit-safe` shim for this; this repo just
uses `git commit -F <file>` until/unless the shim is ported.)

## Long CLI Commands Are Not Allowed

Non-trivial multi-line shell commands are error-prone (quoting, escaping,
line-continuation) and frequently stall the tool round-trip. **Write them to
`scratch/<date>-<slug>.sh` and execute the script instead.** `scratch/` is
gitignored and explicitly throwaway; promote artifacts with lasting value to
a real location (`scripts/`, `docs/`, `plans/`). Always pass an explicit
timeout to `curl`/`wget` (e.g. `--max-time 30`).

## Commit Frequency

Commit aggressively: any sizeable chunk of planned work (a phase, a feature,
a stable checkpoint) **must** be committed before moving on. Losing code to
an uncommitted state is unacceptable. Pushing is handled by `/complete` —
do not push ad hoc between phases.

## Work Loop (owner-ratified 2026-08-22 — replaces the git-flow PR protocol)

plan-time runs a **dramatically streamlined, single-trunk** process. The
prep-time-web ceremony (feat/* → dev → main, PR gates, required checks)
exists to protect a CD pipeline deploying to production; this repo has no
deploy target yet, so that ceremony is deliberately absent
(precedent: `prep-time-research` runs a single `main` trunk for the same
reason; pivot record: `plans/2026-08-22-m1-new-repo-bootstrap.md`
§Process pivot).

The loop:

1. **Plan** the work (`/plan`, Architect persona).
2. **Implement to near-complete** (`/implement`, Coder persona) — local
   commits on `main`, feature-scoped tests, **no push**.
3. **Owner reviews** the working result.
4. **Iterate** with the owner on request — fixes, modifications, minor
   scope additions; commit as you go.
5. **Owner says "complete"** → `/complete`: full local test battery, final
   commit, **push to `main`**.

Rules of the road:

- **Single trunk.** All work happens on `main`. A short-lived local branch
  is allowed only for a risky experiment you might discard — merge or
  delete it within the session; never leave one dangling.
- **Local tests are the gate.** There is no required CI check; `/complete`'s
  battery is the proof, pasted or filed under `implementations/`.
- **PRs are optional**, used only if the owner asks for a diff-review
  surface — never required, never a merge gate.
- **Dormant CI:** the Cloud Build triggers (`plan-time-pr-gate-dev`/`-main`)
  and `plan-time-ci` SA exist but only fire on PRs — effectively off. Do
  not extend or "fix" them; re-activation is an M4/M5 decision, when a
  deploy target gives a gate something to protect.
- **Never push between owner-review checkpoints** — the push at `/complete`
  step 5 is the single publication point of the loop.

## Git Identity & Authentication

- Commits as **Semper Surf** (`semper-surf[bot]@users.noreply.github.com`);
  `gh` + `git` self-authenticate via the GitHub App wrapper/credential
  helper — never stale, no manual refresh.
- **NEVER run `gh auth login`/`switch`/`refresh`; NEVER use a personal
  account** to "fix" auth. Auth failure? See
  `prep-time-web/rules/reference/git-auth.md` (canonical doc; port here if
  this repo diverges).

## Long-Lived Local Jobs — Prevent Sleep

Always wrap long-lived local processes in `caffeinate -i <cmd>` — macOS
will sleep mid-run and kill workers.

## Cloud Auth

- **GCP:** credentials in `~/.config/gcloud` (account `colin@virentic.ai`,
  project `schedule-class-491815`). Tokens expire weekly — if auth fails,
  tell the user to run `gcloud auth login`; no non-interactive workarounds.

## Never Destroy Data or Kill Jobs Without Confirming Safety First

Before killing a running job, deleting files, or launching any operation
that overwrites or discards data:
1. **Confirm the data is safely stored elsewhere.**
2. **State what will be lost** and get confirmation if there is any doubt.
3. If unsure, **do not proceed**. Ask first.

## Worktree Isolation

Operate only inside this repo's worktree. The sibling repos
(`prep-time-web`, `prep-time-research`) may be **read** for porting and
history, but never run commands against their worktrees, dev servers, or
databases from a plan-time session.

## Never Silently Revert Explicit User Instructions

If the user explicitly set a behaviour, never revert it without first
flagging: *"You previously instructed X — I'm about to change it because Y.
Proceed?"* and waiting for confirmation.
