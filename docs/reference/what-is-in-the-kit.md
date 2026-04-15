---
title: "What is in .ai-forward/ — file inventory"
description: "Authoritative inventory of every file under .ai-forward/, with its purpose and the condition under which an adopter may delete it."
type: reference
status: decided
audience: both
tags: [ai-forward, inventory, reference, kit]
related:
  - ../../README.md
  - ../../ADOPT.md
  - ../../.ai-forward/README.md
ai_context: |
  Authoritative inventory of every file `.ai-forward/` ships. Each
  row names the file, states its purpose in one line, and states the
  condition under which an adopter may delete it. The kit's Article 3
  (adopter-first content discipline) binds every entry — any file
  that cannot answer "delete if?" does not ship. Use this as the
  lookup table when `.ai-forward/README.md`'s prose is not enough.
retrieval_hooks:
  - "What files are in the AI-Forward kit?"
  - "What does each file in .ai-forward/ do?"
  - "Which files in the AI-Forward kit are safe to delete?"
  - "What can be removed from .ai-forward/?"
not_for:
  - "The post-adoption prose — see .ai-forward/README.md."
  - "The adoption procedure — see ADOPT.md at the repo root."
  - "Why the kit is shaped this way — see ../explanation/why-a-kit.md."
constitutional_basis:
  - article-3
provenance:
  editorial_responsibility:
    responsible_party: wandering-monster
    contact: info@wanderingmonster.dev
    jurisdiction: EU
aio_version: "0.2.0-wip"
---

# What is in `.ai-forward/` — file inventory

## Summary

`.ai-forward/` is the directory adopters copy into their repo root. It
contains one vendored executable (the AIo linter), one reference doc
(the manifesto), two adopter-edited root files (the constitution and
`AGENTS.md`), and four document templates (one per AIo document type
the kit ships). Every file has a single deletion condition; if none
applies, the file stays.

## Inventory

| Path | Type | Purpose | Delete if… |
|---|---|---|---|
| `.ai-forward/README.md` | Adopter-edited root | Post-adoption guide — what was copied in, what to edit first, how to run the linter, what not to touch. | Never. This is the file the adopter reads after copying the kit. |
| `.ai-forward/constitution.md` | Adopter-edited root | Template for the adopter's own project constitution. Three pre-filled articles, two slots. | Your project already has a constitution you want to keep. |
| `.ai-forward/AGENTS.md` | Adopter-edited root | Entry file read by coding agents. Template with non-inferable placeholder slots. | Your project already publishes an `AGENTS.md` at its own repo root. |
| `.ai-forward/PRINCIPLES.md` | Reference | Verbatim copy of the AI-Forward Coding Principles manifesto. | Your project does not want to vendor the manifesto and prefers to link to it upstream. |
| `.ai-forward/docs/runbooks/_template.md` | Template | AIo v0.2.0-wip runbook template. Exercises trust-class tags, `pattern:`, `pause_conditions`, the five mandatory body sections. | Your project has no runbooks (executable procedures). |
| `.ai-forward/docs/howto/_template.md` | Template | AIo howto template with numbered steps and `not_for` negative scope. | Your project writes no task-oriented guides. Rare. |
| `.ai-forward/docs/reference/_template.md` | Template | AIo reference template with table-style body and `## See also` gating. | Your project has no lookup-style documentation. |
| `.ai-forward/docs/explanation/_template.md` | Template | AIo explanation template with prose body and optional `## Open questions`. | Your project does not record design rationale as separate documents. |
| `.ai-forward/tools/aio-lint.py` | Vendored | AIo reference linter, byte-identical from upstream at a pinned commit. | Never in place. Re-vendor by replacing wholesale when upstream AIo releases. |

## Rules governing inventory changes

- A new file ships in `.ai-forward/` only if its "delete if…"
  condition is non-trivial and distinct from every other entry.
- A vendored file (currently only `aio-lint.py`) is byte-identical to
  its upstream source, with a one-line header comment recording the
  source commit.
- Templates **must** lint clean against the vendored linter before a
  change to them is accepted. See [the kit's
  constitution](../../constitution.md), Article 2 (AIo fidelity) and
  Article 3 (adopter-first content discipline).

## See also

- [`../../README.md`](../../README.md) — the public landing page.
- [`../../ADOPT.md`](../../ADOPT.md) — the brownfield adoption
  walkthrough.
- [`../../.ai-forward/README.md`](../../.ai-forward/README.md) — the
  post-adoption prose version of this inventory.

## Not this document

- **Post-adoption prose** — see
  [`../../.ai-forward/README.md`](../../.ai-forward/README.md).
- **The adoption procedure** — see
  [`../../ADOPT.md`](../../ADOPT.md).
- **Why the kit is shaped this way** — see
  [`../explanation/why-a-kit.md`](../explanation/why-a-kit.md).
