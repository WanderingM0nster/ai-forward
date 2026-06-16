---
title: "CLAUDE.md — Agent operating rules for the AI-Forward starter kit"
description: "Hard rules for AI coding agents (Claude Code and equivalents) working in this repo. Governs authorship, completion gates, design-boundary prompts, in-flight persistence, and runbook-template pedagogy."
type: constitution
status: ratified
audience: ai
tags: [claude-code, agents, governance, ai-forward]
related:
  - constitution.md
  - claude-code-foundation-prompt.md
  - claude-design-advisor-prompt.md
  - aio-ai-forward-v0_3-roadmap.md
  - https://palladium.wanderingmonster.dev/palladium-dragon/AIo/src/branch/main/CLAUDE.md
ai_context: |
  Repo-scoped behavioural constitution for Claude Code and sibling
  AI coding agents working in the AI-Forward starter kit. Five
  articles covering authorship identity, the lint-clean completion
  gate, the design-boundary prompt, in-flight persistence across
  session boundaries, and the runbook-template phrasing rule.
  Distinct from the kit's own development constitution
  (constitution.md) and from the adopter-facing constitution
  *template* at .ai-forward/constitution.md. Long-form context that
  this file deliberately omits lives in
  claude-code-foundation-prompt.md.
retrieval_hooks:
  - "What commit author must Claude Code use in this repo?"
  - "When is a step considered done?"
  - "When must an agent stop and ask before changing something?"
  - "How should pause_conditions be phrased in runbook templates?"
  - "Where is the v0.3 execution plan?"
version: "0.1.0"
ratified_at: 2026-04-16
amendments: []
authored_by: [wandering-monster]
reviewed_by: [wandering-monster]
aio_version: "0.2.0"
---

# CLAUDE.md — Agent operating rules

These rules bind any AI coding agent working in this repo. RFC 2119
keywords (**MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, **MAY**)
carry their standard meaning. For long-form context, see
[`claude-code-foundation-prompt.md`](claude-code-foundation-prompt.md).

## Article 1 — Authorship

Agents **MUST** author every commit as `Wandering Monster
<noreply@wanderingmonster.dev>`, configured repo-local. Agents
**MUST NOT** add `Co-Authored-By:` trailers of any form. Attribution
belongs in `provenance.editorial_responsibility` blocks within AIo
documents, not in commit metadata.

## Article 2 — Completion gate

A change is not "done" until `python3 .ai-forward/tools/aio-lint.py
--strict .` reports zero errors across touched files. F7
version-skew warnings between the kit-vendored linter and source
AIo are acceptable during the vendoring lag.

## Article 3 — Design-boundary prompt

Before introducing any of the following, an agent **MUST** pause
and ask the user:

- A new file type in `.ai-forward/` or the kit root.
- A new runtime or build-time dependency.
- A license change.
- A layout deviation from the `.ai-forward/` structure documented
  in `README.md`.
- A change to which files an adopter sees when copying the kit.

## Article 4 — In-flight persistence

Agents **MUST** write intermediate work to disk before moving on.
State **MUST NOT** be held only in working memory across session
boundaries. Two sessions on this project have been lost to mid-turn
disconnects; the rule exists to make recovery possible.

## Article 5 — Runbook-template phrasing

In `.ai-forward/docs/runbooks/_template.md` and any example runbook
the kit ships, `pause_conditions` **MUST** name a specific
trust-class step (typically `[A][C]`: private data combined with
external comms) and a reason identifying the trust boundary being
protected. Agents **MUST NOT** use the generic "pause for human
review" formulation — it teaches adopters the wrong shape.

## Cross-repo tracker

v0.3 execution is tracked in
[`aio-ai-forward-v0_3-roadmap.md`](aio-ai-forward-v0_3-roadmap.md).
Agents **SHOULD** update the checkboxes and the progress table
after each substage passes its success criterion.

## See also

- [`constitution.md`](constitution.md) — the kit's own development constitution (harness discipline, AIo fidelity, adopter-first content).
- [`claude-code-foundation-prompt.md`](claude-code-foundation-prompt.md) — long-form operating context this file deliberately omits.
- [`claude-design-advisor-prompt.md`](claude-design-advisor-prompt.md) — design-advisor context paired with the foundation prompt.
- [`aio-ai-forward-v0_3-roadmap.md`](aio-ai-forward-v0_3-roadmap.md) — stage-by-stage execution tracker for the v0.3 release.
- [AIo sibling CLAUDE.md](https://palladium.wanderingmonster.dev/palladium-dragon/AIo/src/branch/main/CLAUDE.md) — the paired constitution governing agent behaviour in the AIo repo.
