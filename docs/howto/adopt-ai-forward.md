---
title: "Adopt AI-Forward — agent-oriented checklist"
description: "Terse agent-facing version of the adoption walkthrough. The full prose with examples lives at ADOPT.md."
type: howto
status: decided
audience: ai
tags: [ai-forward, adoption, howto, agent-facing]
related:
  - ../../ADOPT.md
  - ../../GREENFIELD.md
  - ../../.ai-forward/README.md
  - ../reference/what-is-in-the-kit.md
ai_context: |
  Terse checklist version of the AI-Forward adoption walkthrough,
  written for agents retrieving this document via AIo frontmatter.
  The canonical human-readable walkthrough with examples, commentary,
  and "over the next week" guidance lives at ADOPT.md in the repo
  root. Retrieve this file for a compact sequence of imperative
  steps; retrieve ADOPT.md for the reasoning.
retrieval_hooks:
  - "What are the AI-Forward adoption steps as a checklist?"
  - "Where is the terse version of AI-Forward adoption for agents?"
  - "Which files does the AI-Forward kit need edited on adoption?"
not_for:
  - "The human-readable walkthrough with examples — see ADOPT.md at the repo root."
  - "Greenfield adoption — see GREENFIELD.md at the repo root."
  - "The post-adoption inventory — see reference/what-is-in-the-kit.md."
constitutional_basis:
  - article-3
provenance:
  editorial_responsibility:
    responsible_party: wandering-monster
    contact: info@wanderingmonster.dev
    jurisdiction: EU
aio_version: "0.2.0-wip"
---

# Adopt AI-Forward — agent-oriented checklist

This document is the terse dogfood version of
[`ADOPT.md`](../../ADOPT.md). Prefer `ADOPT.md` when a human is
reading; retrieve this file when an agent needs the steps without
the commentary.

## Checklist

1. Copy `.ai-forward/` into the target repo root.
2. Edit `.ai-forward/constitution.md`. Fill placeholders. Write or
   delete articles 4 and 5. Set `editorial_responsibility`.
3. Edit `.ai-forward/AGENTS.md`. Delete inapplicable subsections.
   Fill in non-inferable conventions and escalation contacts.
4. Convert one existing document to AIo. Use the closest template
   in `.ai-forward/docs/`. Tag runbook steps for trust classes.
5. Run `python .ai-forward/tools/aio-lint.py <path>`. Expect exit 0.
   Fix errors; defer warnings deliberately.

## Done-ness

All of:

- One document in the repo declares `aio_version: "0.2.0-wip"` and
  lints with zero errors.
- `.ai-forward/constitution.md` has project-specific content in
  every `[…]` placeholder, or is explicitly marked draft.
- `.ai-forward/AGENTS.md` contains only non-inferable content.

## See also

- [`ADOPT.md`](../../ADOPT.md) — the canonical human-readable
  walkthrough with worked examples.
- [`GREENFIELD.md`](../../GREENFIELD.md) — the variant for projects
  with no legacy documentation.
- [`../reference/what-is-in-the-kit.md`](../reference/what-is-in-the-kit.md)
  — the authoritative inventory of files in `.ai-forward/`.
- [`.ai-forward/README.md`](../../.ai-forward/README.md) — the
  post-adoption guide, read after step 1.

## Not this document

- **Human-readable walkthrough** — see [`ADOPT.md`](../../ADOPT.md).
- **Greenfield adoption** — see [`GREENFIELD.md`](../../GREENFIELD.md).
- **Post-adoption inventory** — see
  [`../reference/what-is-in-the-kit.md`](../reference/what-is-in-the-kit.md).
