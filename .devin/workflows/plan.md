---
description: Create a new planning document under plans/ following the project's plan-doc policy (rules/shared.md §Plans)
---

# /plan — author a planning document

(Ported from `prep-time-web@816cfd05 .devin/workflows/plan.md`; PrepTime's
§2.5 conventions checklist replaced with plan-time's doctrine checklist —
grow it as this repo gains invariants.)

Use this workflow whenever the user asks for a plan, a write-up, a roadmap
entry, or a design doc for upcoming work. The output is **always** a markdown
file under `plans/` (or `plans/backlog/` if the work is more than a quarter
out) — never a chat-only summary.

**Hard rule:** planning turns produce only a markdown file under `plans/`.
Never edit code, schema, or config. Never auto-continue into implementation.

## Why this exists

Plans are the unit of work coordination. They survive across sessions, get
reviewed, get amended, and become the source of truth for implementation
(`/implement`). A chat-only sketch is invisible to the next session.

---

## Steps

### 1. Confirm scope and location

- One file per plan. Filename format: `YYYY-MM-DD-<plan-name>.md`.
- **Near-term work**: `plans/`. **Further-out**: `plans/backlog/`.
- A plan represents **≤4 weeks of single-developer effort** (roadmap
  milestones may map to one plan each). If bigger, split before writing.
- If the plan supersedes an existing one, **rename the existing file via
  `git mv`** so history is preserved, then rewrite contents. Never leave two
  files claiming the same milestone.

### 2. Required document structure

1. **Title heading** — `# YYYY-MM-DD — <name>`.
2. **Status preamble** — `**Status:**`, roadmap milestone link,
   `**Triggered by:**`.
3. **Phase checklist** at the top of the document — boxes flip `[ ]` → `[x]`
   as phases complete, with commit hashes inline. **No plan ships without
   this checklist.**
4. **Goal** — what is true at the end, expressed as testable outcomes.
5. **Non-goals** — deliberately deferred items with one-line rationales.
6. **Design** — schema deltas, mental model, file/module impact. Cite
   specific files and line ranges.
7. **Phases** — each with a short name + estimate, concrete deliverables
   (file paths, function names), and **acceptance criteria as testable
   outcomes** — never "looks right." Runnable as automated checks wherever
   possible.
8. **Total estimate**.
9. **Risks & mitigations**.
10. **Open questions** — numbered, each with a proposed default so review is
    bounded. Mark "(for review, not blocking)" where applicable.
11. **Definition of done** — checklist mirroring the goals.

### 2.5. Doctrine checklist (the "did you remember…" gate)

Every plan must explicitly address each item, either folded into a phase or
marked "N/A — `<one-line reason>`":

- [ ] **Constraint templates.** Any new constraint enters via the closed
      template library with its one-page rigor (`rules/shared.md` §Product
      doctrine) — never an inline special case.
- [ ] **No meta-language.** Nothing in the plan lets users compose arbitrary
      cross-entity constraint logic.
- [ ] **Chat as configurator.** Intake/chat features map vocabulary onto
      existing templates only.
- [ ] **Porting provenance.** Files ported from `prep-time-web` are named
      with source paths, get provenance headers, and are adapted to the
      abstract schema on the way in.
- [ ] **Anchor coverage.** Design decisions are checked against all three
      anchor verticals (`docs/design/anchor-domains.md`), not just one.
- [ ] **Roadmap row updated** in the same commit as the plan file.

### 3. Living document

- Flip checklist boxes as phases land; cite commit hashes.
- Mark completed phase headings `✅ … — DONE (commit <hash>)`.
- Promote major design pivots into the document body, not just the chat.
- On completion: `**Status:** COMPLETE — all N phases done` + roadmap
  milestone checked off.

### 4. Roadmap linkage

The roadmap is `plans/2026-08-22-job-family-roadmap.md`. Update the owning
milestone row in the same commit as the plan file. Milestone numbering =
execution order; if N depends on M, M's number must be lower.

### 5. Commit (locally — push belongs to `/complete`)

// turbo
1. `git branch --show-current` first — should be `main` (§Work Loop).
2. `git add plans/<file>` (+ roadmap).
3. `git commit -m '<short imperative summary>'` (multi-line bodies via
   `git commit -F scratch/<date>-msg.txt`).
4. No push — the owner reviews the plan locally; `main` is pushed at the
   loop's `/complete` step (or on explicit owner request).

### 6. Report back

- One-paragraph summary of headline design choices.
- The phase list as flat bullets.
- Commit hash + branch.
- Recommended **next step**.

---

## Anti-patterns

- ❌ Drafting a plan in chat without committing a markdown file.
- ❌ Skipping the top-of-doc phase checklist.
- ❌ Phases without testable acceptance criteria.
- ❌ Plans larger than ~4 weeks that aren't split.
- ❌ Leaving a superseded plan file in place — `git mv` and rewrite.
- ❌ Silently omitting any §2.5 doctrine item.
