---
title: ".ai-forward/ — Post-adoption guide"
description: "What you copied in, what to edit first, what to delete, and how to run the linter. Read this after copying .ai-forward/ into your repo."
type: howto
status: draft
audience: both
tags: [ai-forward, adoption, howto]
related:
  - constitution.md
  - PRINCIPLES.md
  - AGENTS.md
ai_context: |
  Orientation for a project that has just copied the .ai-forward/
  directory into its repo root. Covers the three or four files that
  need project-specific content immediately, the templates that can be
  deleted if they do not apply, one command to invoke the linter, and
  the file that must not be edited in place (the vendored linter).
retrieval_hooks:
  - "What is .ai-forward/?"
  - "What do I edit after copying the AI-Forward kit?"
  - "Which files in .ai-forward/ are safe to delete?"
  - "How do I run the AIo linter?"
  - "Why shouldn't I edit tools/aio-lint.py?"
not_for:
  - "The brownfield adoption walkthrough — see ../ADOPT.md at the repo root of the starter kit."
  - "The five-pillar philosophy — see PRINCIPLES.md."
  - "The AIo specification — see https://palladium.wanderingmonster.dev/palladium-dragon/AIo"
constitutional_basis:
  - article-3
provenance:
  editorial_responsibility:
    responsible_party: wandering-monster
    contact: info@wanderingmonster.dev
    jurisdiction: EU
aio_version: "0.2.0"
---

# `.ai-forward/` — post-adoption guide

You have copied the `.ai-forward/` directory into your repo. This file
is read after adoption, not before — the brownfield walkthrough lives
at [`ADOPT.md`](../ADOPT.md) in the kit's own repository.

## What you just copied in

`.ai-forward/` is a starter kit for adopting the AI-Forward Coding
Principles and the [AIo documentation
specification](https://palladium.wanderingmonster.dev/palladium-dragon/AIo).
It is a directory of files, not a tool. Every file in it either ships
verbatim (the vendored linter, `PRINCIPLES.md`) or is a template you
edit to fit your project.

The philosophy lives in [`PRINCIPLES.md`](PRINCIPLES.md). The AIo
schema lives in
[AIo SPEC.md](https://palladium.wanderingmonster.dev/palladium-dragon/AIo/src/branch/main/SPEC.md).
Nothing in this kit replaces either; the kit is the scaffolding that
lets your project follow both.

## What to edit immediately

Three files need project-specific content before the kit is useful.
Do them in this order:

1. **[`constitution.md`](constitution.md).** Replace the bracketed
   placeholders (project name, authors, reviewers,
   `editorial_responsibility`). Articles 1–3 are pre-filled and
   defensible as-is for most projects; articles 4 and 5 are slots —
   replace them with rules your project actually needs, or delete
   article 5 entirely. Three articles is a valid constitution.
2. **[`AGENTS.md`](AGENTS.md).** Fill in the project-specific
   conventions and the escalation contacts. The goal is non-inferable
   signal: tool choices, build commands, conventions the agent cannot
   read off `package.json` or the directory tree. Delete any
   subsection that does not apply to your project.
3. **[`PRINCIPLES.md`](PRINCIPLES.md).** Do not edit. Ships verbatim
   as reference material. If your project wants a shorter summary,
   write a separate explanation document — do not trim this copy.

## What to delete if it doesn't apply

Every template in `.ai-forward/docs/` is deletable. Adopters should
keep only the templates they will actively use.

| File | Delete if… |
|---|---|
| `docs/runbooks/_template.md` | Your project has no runbooks (executable procedures). Common for libraries and pure-reference repositories. |
| `docs/howto/_template.md` | Your project writes no task-oriented guides. Rare — most projects have at least one. |
| `docs/reference/_template.md` | Your project has no lookup-style documentation (schemas, flags, enums). |
| `docs/explanation/_template.md` | Your project does not record design rationale as separate documents. |

The templates lint clean as-is. Delete a template file wholesale;
do not hollow it out. A template with placeholder content replaced
by `TODO` teaches the wrong shape.

## How to run the linter

The linter is a single-file Python script with two dependencies
(`pyyaml` and `jsonschema`).

```bash
pip install pyyaml jsonschema
python .ai-forward/tools/aio-lint.py .
```

Exit codes:

- `0` — no findings.
- `1` — warnings only.
- `2` — one or more errors.

The default scope is every `.md` file that declares `aio_version` in
its frontmatter. Files without AIo frontmatter are skipped silently
(use `--strict-scope` to lint every `.md` in the tree).

## Recommended linter posture

The linter has no config file. Policy decisions are made by choosing
how you invoke it. Two recommendations:

- **Run `--strict` in CI.** Treats warnings as errors in the exit
  code. This promotes `PR1` (editorial-responsibility reminder for
  EU-audience documents), `CB1` (dangling `constitutional_basis`
  references), `P3` (staleness on version-pinned external references),
  and `F10` (over-aged `inbox` documents) from advisory to blocking.
  For EU-deployed projects, `PR1` is particularly load-bearing —
  Article 50(4) of the EU AI Act makes editorial responsibility
  legally meaningful.
- **Do not run `--strict-scope` until your whole tree is AIo-claimed.**
  The default scope (files declaring `aio_version`) is what lets
  brownfield adoption happen one document at a time.

The full list of linter codes and their meanings is in
[AIo SPEC.md → Conformance
rules](https://palladium.wanderingmonster.dev/palladium-dragon/AIo/src/branch/main/SPEC.md#conformance-rules).
Each code has a one-line definition and a severity (error or
warning); use the spec to triage anything the linter reports that
this guide does not name explicitly.

## What not to touch

- **`tools/aio-lint.py`.** Vendored verbatim from AIo at a specific
  commit (recorded in the one-line comment at the top of the file).
  Do not edit it in place. When a new AIo release drops, re-vendor
  by replacing the file wholesale and updating the header comment.
  If you find a case where the linter disagrees with AIo SPEC.md,
  the linter is the bug — file it upstream at the AIo repository,
  do not patch locally.

## See also

- [`constitution.md`](constitution.md) — the project constitution
  template. Edit first.
- [`PRINCIPLES.md`](PRINCIPLES.md) — the AI-Forward five-pillar
  manifesto. Reference, not editing target.
- [`AGENTS.md`](AGENTS.md) — the entry file read by coding agents.
  Edit second.

## Not this document

- **The brownfield adoption walkthrough** — see `ADOPT.md` at the
  root of the AI-Forward starter kit's own repository.
- **The five-pillar philosophy** — see
  [`PRINCIPLES.md`](PRINCIPLES.md).
- **The AIo specification** — see
  [AIo SPEC.md](https://palladium.wanderingmonster.dev/palladium-dragon/AIo/src/branch/main/SPEC.md).
