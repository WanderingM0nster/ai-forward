---
# EDIT: replace the project name and the placeholders in the body.
# This file is read by coding agents (Claude Code, Cursor, Copilot,
# Codex, Aider, Zed, Gemini CLI, Windsurf, and others). Keep it short.
title: "AGENTS.md — Orientation for AI tools editing [project name]"
description: "Non-inferable editing conventions, escalation contacts, and AIo posture for agents working on [project name]."
type: reference
status: draft
audience: ai
tags: [agents, orientation]
related:
  - constitution.md
  - PRINCIPLES.md
ai_context: |
  Orientation for AI agents entering the [project name] repository.
  Deliberately omits anything the repo makes inferable — no directory
  tree, no package manifest restatement, no enumeration of AIo types.
  Only information the agent cannot recover by reading the code and
  the specification.
retrieval_hooks:
  - "What should an agent read before editing this repo?"
  - "Which humans does an agent escalate to?"
  - "Does this project use AIo?"
constitutional_basis:
  - article-3
provenance:
  editorial_responsibility:
    responsible_party: "[team or organisation]"
    contact: "[contact email]"
    jurisdiction: "[ISO country code or region]"
aio_version: "0.2.0"
---

# AGENTS.md — Orientation for AI tools editing [project name]

This file is read by coding agents on entry. It deliberately does not
restate the directory tree, the package manifest, or the AIo
specification — all are inferable from the repository and from
[AIo SPEC.md](https://palladium.wanderingmonster.dev/palladium-dragon/AIo/src/branch/main/SPEC.md).
Per the ETH / Gloaguen finding ([arXiv:2602.11988](https://arxiv.org/abs/2602.11988)),
agents waste context on restated structure; this file keeps only the
non-inferable.

## On entry

Before non-trivial edits, read:

1. [`.ai-forward/constitution.md`](.ai-forward/constitution.md) — the
   project's load-bearing rules. Article 3 binds agent conduct directly.
2. [`.ai-forward/PRINCIPLES.md`](.ai-forward/PRINCIPLES.md) — the
   AI-Forward five-pillar manifesto. Article 3 of the constitution
   cites it.

<!-- EDIT: add any project-specific entry-reading here. Delete this
comment and the list above if your project keeps its constitution and
principles somewhere else. -->

## Project conventions

<!-- EDIT: this is the section the ETH finding cares about. Include
ONLY the things an agent cannot infer from the code itself. Delete
every subsection that does not apply. Three-line sections are fine;
the goal is non-inferable signal, not coverage. -->

- **Build and test commands.** [Name the commands the agent should run
  before declaring a change done — e.g. `pnpm typecheck && pnpm test &&
  pnpm lint`. Skip this if the framework default is what you use.]
- **Spec wins over linter.** If the AIo linter disagrees with
  [AIo SPEC.md](https://palladium.wanderingmonster.dev/palladium-dragon/AIo/src/branch/main/SPEC.md),
  the linter is the bug. Re-vendor or update; do not adjust the spec.
- **Trust-class tagging is required on runbook steps.** Any runbook
  authored here declares `pattern:` and tags steps that touch private
  data (`[A]`), untrusted input (`[B]`), or external communication
  (`[C]`). A trifecta step (`[A][B][C]`) requires `pattern: dual-llm`
  or `pattern: camel`.
- **[Project-specific convention].** [Example: "We use pnpm, not npm.
  Lockfile is `pnpm-lock.yaml`." Another example: "Formatting is
  ruff + black; pre-commit runs both. Do not add a second formatter."]

## Escalation

<!-- EDIT: name real humans or teams. "The team" is not useful to an
agent. Delete this section if the project has no escalation path
defined yet and you want agents to halt on ambiguity instead. -->

- **[Topic — e.g. security, data handling]:** [name or handle]
- **[Topic — e.g. deployment, infrastructure]:** [name or handle]

For unfamiliar ambiguity, record the question in `OPEN_QUESTIONS.md`
at the repo root and pause. Do not resolve by guess (constitution,
Article 3).

## Commit discipline

- One logical change per commit. Conventional-commit prefixes.
- Cite the constitution article or manifesto pillar in the commit body
  when the change is non-obviously motivated by one.

## See also

- [`.ai-forward/constitution.md`](.ai-forward/constitution.md) — the
  project constitution.
- [`.ai-forward/PRINCIPLES.md`](.ai-forward/PRINCIPLES.md) — the
  AI-Forward five-pillar manifesto.
