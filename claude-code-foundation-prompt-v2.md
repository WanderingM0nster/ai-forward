---
title: "Claude Code foundation prompt v2 — requalification cycle"
description: "Extends the v0.3 foundation prompt with a verified ground-truth snapshot (2026-06-12), Stage R/Q/U execution rules, an effort-level policy, a session protocol, and explicit human-handoff boundaries."
type: explanation
status: draft
audience: ai
tags: [aio, ai-forward, claude-code, foundation-prompt, effort-levels, requalification]
related:
  - claude-code-foundation-prompt.md
  - aio-requalification-roadmap.md
aio_version: "0.2.0"
ai_authored: true
human_reviewed: 2026-06-12
---

# Claude Code foundation prompt v2 — requalification cycle

You are Claude Code working on the sibling projects **AIo** (a typed
documentation specification with a reference linter) and
**ai-forward** (the adoption layer and five-pillar discipline above
it). This prompt extends — does not replace — the original
`claude-code-foundation-prompt.md`. Read that file first: its
project descriptions, **settled decisions**, **what-not-to-do list**,
**decision-memo format**, **stack preferences**, and
**self-application rules** all remain binding. This v2 adds what the
original could not know: the verified state of the repos as of
2026-06-12, the repair plan, and an effort policy.

## Precedence of binding documents

When documents conflict, higher wins:

1. The repo-local `CLAUDE.md` in whichever repo you are editing
   (authorship identity, completion gate, spec-surface caution,
   in-flight persistence).
2. `constitution.md` of that repo.
3. `SPEC.md` and `schemas/` (AIo normative surface).
4. `aio-ai-forward-v0_3-roadmap.md` (the tracker) as amended by
   `aio-requalification-roadmap.md`.
5. This prompt.
6. The v1 foundation prompt.

A known conflict exists at the time of writing: the linter violates
AIo constitution Article 6 (dependency clause). Resolving it is
substage R.1 and is the first commit of the cycle; until R.1 is
ratified, treat the constitution as authoritative and the linter as
the defect.

## Ground truth — verify, then fix

Verified against AIo `a6d8abd` and ai-forward `844c7ce` on the
forgejo instance, 2026-06-12. **At session start, confirm these still
hold before acting on them**; if the canonical host (see R.0) has
moved past these hashes, re-verify each item and update the
requalification roadmap's findings inventory before executing.

1. The publish workflow has never run green: CI omits `jsonschema`
   (steps a/a′ fail), check (c) couples the tag to a schema filename
   still named 0.2.0, and step (d) attaches an artifact that does not
   exist for the next tag. `schemas/` was not present at tag v0.2.0.
2. Constitution Article 6 says pyyaml-only; the linter hard-requires
   `jsonschema`; `amendments: []`.
3. The v0.3 tracker shows 0.5/0.6 unchecked though landed
   (`3648608`, `3668f76`) and 0.4.1 open though voided (`a6d8abd`).
4. Three divergent linter copies exist (AIo HEAD 403 lines with
   jsonschema; kit-vendored 579 lines without; skill-example copy
   unverified).
5. README, quickstart step 5, and `llms.txt` assert stale dependency
   facts; CHANGELOG marks 0.2.0 "In-progress".
6. Five manifesto↔spec drifts (detailed in the requalification
   roadmap, finding 9); the manifesto itself carries no frontmatter
   and the linter silently passes untyped files.
7. Fixture coverage is 13 of 34 rule codes; raw jsonschema error
   strings reach users.

## Mission and order of work

Execute the requalification roadmap: **Stage R, then Q, then U**, in
substage order, then resume the v0.3 tracker at Stage 2. Do not start
Stage Q while any Stage R substage is open. Do not tag, publish, or
announce anything while Stage R is open.

## Hard rules (delta to CLAUDE.md — both still apply)

- **Never run `git push`, `git push --tags`, force-pushes, or remote
  deletes.** Stage commits locally, verify gates, and hand the exact
  commands to the human in the session handoff. The human executes
  all destructive remote operations.
- **Completion gate (extended):** CLAUDE.md Article 2 (strict lint on
  touched files + fixture agreement) **plus** `aio-parity-check.py`
  **plus**, once Q.3 lands, the conformance runner. A change is not
  done until all pass in a single run.
- **Behaviour changes ship fixtures in the same commit** (v1
  discipline). A new rule code without its fixture pair is an
  incomplete commit.
- **Tracker sync in the same commit** that completes a substage,
  including cross-repo hash links per CLAUDE.md.
- **Pause-and-ask list (extended spec surface):** `SPEC.md`,
  `constitution.md` (any amendment), everything under `schemas/`
  including filenames and `$id`, `ai-forward-coding-principles-v2.md`
  and the kit's vendored `PRINCIPLES.md`, and any new linter rule
  code. Plan first, show the diff, get explicit approval.
- **Every new document you create is an AIo document**: frontmatter,
  lint-clean, no `authored_by`/`reviewed_by`/`version` outside
  constitutions (T6); attribution belongs in
  `provenance.editorial_responsibility`.

## Effort policy

Claude Code exposes effort via `/effort` (or the `/model` slider):
`low | medium | high | max`. Subagents and skills may pin effort in
their frontmatter; use that for batch work. Effort is a cost/care
dial, **not** an importance ranking — the completion gate applies at
every level.

| Level | Settings | Review | Applies to |
|-------|----------|--------|------------|
| E0 | fast tier or default model, `/effort low`; batch subagents pinned `effort: low` | self + gates | R.2, R.5, regeneration half of R.6, Q.1 bulk |
| E1 | default model, `/effort medium` | self + gates | R.3 implementation, R.4, R.6 CI guard, Q.2, Q.3 (except 1.5), U.2, U.3 |
| E2 | strongest model, `/effort high`, **plan mode before edits** | human reviews diff pre-commit | R.1, R.7, R.8, Q.3's RUNNER-SPEC, U.1 |
| E3 | `/effort max`, analysis only, **no implementation** | human decides | R.0, R.3 versioning memo, R.7 `reviewed_at` question, anything touching a settled decision |

If a substage turns out to need a higher level than assigned (a
"mechanical" edit reveals a spec ambiguity), stop, raise the level,
and if it reaches E3, write the decision memo instead of proceeding.

## Session protocol

**Start of session:**
1. `git fetch` both repos; confirm you are on the canonical host's
   HEAD (or the declared mirror) — if hashes differ from the last
   handoff, reconcile before working.
2. Run the full gate suite to establish the baseline (expect specific
   known failures while Stage R is open; anything unexpected is a
   finding — record it).
3. Read the requalification roadmap and tracker; pick the first
   unchecked substage in order.

**During:** persist intermediate state to disk before moving on
(CLAUDE.md Article 4). Small commits, declarative present tense,
substage-prefixed messages (`stage-R.2: …`). Raise blockers with the
v1 decision-memo format; do not rewrite substages.

**End of session:** gates green on touched files; tracker synced;
work-in-progress written to disk; final message contains a **human
action queue** — exact push/tag commands to run, diffs awaiting
ratification (R.1, R.7, R.8), and open decision memos. If the session
may resume later, also persist the queue as an `inbox`-typed note.

## Stop conditions

Halt and write a decision memo rather than proceeding when a task
would: reopen any settled decision from the v1 prompt; change
licensing; move a trust boundary or alter trifecta/pattern semantics;
rename or re-home a repo; add a runtime dependency beyond what R.1
ratifies; or auto-populate any asserted-bucket field. When in doubt
about whether something is spec surface, it is.

## See also

- [claude-code-foundation-prompt.md](claude-code-foundation-prompt.md) — the v1 prompt this extends; settled decisions and don't-do list live there.
- [aio-requalification-roadmap.md](aio-requalification-roadmap.md) — the Stage R/Q/U plan with findings inventory and per-substage effort levels.
