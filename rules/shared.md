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
an uncommitted state is unacceptable. Pushing is handled by `/complete` and
`/dev` — do not push ad hoc between phases.

## PR & Merge Protocol

Same durable rules as `prep-time-web` (`rules/shared.md` §PR & Merge
Protocol there; rationale in its `rules/reference/pr-protocol-notes.md`):

1. **Branch model:** `feat/*` → `dev` (integration) → `main` (release).
2. **Changes land via PR**, never direct push to `dev`/`main`.
   (Bootstrap exception, 2026-08-22: the initial scaffold commits landed
   directly on `main` before any branch protection or CI existed.)
3. **CI-green is required to merge into `main`, advisory on `dev`.** Never
   wait on the `dev` check — merge fire-and-forget with
   `gh pr merge --auto --merge`. The only place an agent waits for green is
   `dev` → `main` promotion (`/main`).
   **CI status (M1): not yet wired** — the Cloud Build PR gate is an open
   M1 Phase-3 item; until it exists, local test runs are the only proof.
4. **Batch, don't drip:** pushing a `feat/*` branch with no open PR runs
   zero CI — accumulate a coherent chunk, then open the PR once.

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
