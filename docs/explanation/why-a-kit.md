---
title: "Why a kit, not a CLI"
description: "Why AI-Forward ships as files an adopter copies rather than as a generator, scaffolder, or runtime harness."
type: explanation
status: decided
audience: both
tags: [ai-forward, rationale, explanation, kit-design]
related:
  - ../../constitution.md
  - ../../README.md
  - ../../.ai-forward/PRINCIPLES.md
ai_context: |
  Explanation document for why the AI-Forward kit is a set of files
  rather than a CLI, generator, or runtime harness. Grounded in the
  harness-over-agent thesis of the AI-Forward manifesto and in the
  kit constitution's Article 1. Read this if the question "why isn't
  there an installer?" is open.
retrieval_hooks:
  - "Why is AI-Forward a kit, not a CLI?"
  - "Why doesn't the AI-Forward kit have a generator?"
  - "What is the design justification for the kit's shape?"
not_for:
  - "The adoption procedure — see ADOPT.md at the repo root."
  - "The constitution governing the kit — see constitution.md at the repo root."
  - "The five-pillar philosophy — see .ai-forward/PRINCIPLES.md."
constitutional_basis:
  - article-1
  - article-3
provenance:
  editorial_responsibility:
    responsible_party: wandering-monster
    contact: info@wanderingmonster.dev
    jurisdiction: EU
aio_version: "0.2.0-wip"
---

# Why a kit, not a CLI

## The question

Every adoption tool in adjacent ecosystems is executable. Spec Kit is
a CLI. OpenSpec is a CLI. Cookiecutter, Yeoman, `create-react-app`,
`rails new` — the established shape for "help me start a project with
these conventions" is a command. The AI-Forward starter kit is
deliberately not a command. It is a directory of files an adopter
copies by hand.

## The reasoning

The AI-Forward manifesto's thesis is **harness over agent**: the
typed, scoped, provenance-tagged surfaces on which agents operate are
the primary engineering artifact, and agents are commodities. The
kit applies that thesis to itself. If the kit were a generator, the
harness the adopter ends up with would be the output of a program
they did not read — a black-box of templates materialised by a build
step. The adopter would have a harness they cannot inspect, edit
confidently, or meaningfully version against the spec it conforms
to.

A kit as files reverses that. The adopter reads every file before it
lands in their repo. The diff of "what the kit added" is visible in
`git diff`. Upgrading the kit is a directory-level diff, not a
black-box re-run. When a template does not apply, the adopter
deletes a file — a reversible act — rather than setting a flag in a
generator config that ships with unknown defaults.

Generators also couple the kit to an execution environment. A Node
generator needs Node, a Python generator needs Python, a Rust
scaffolder needs a compiled binary. A directory of files needs
nothing beyond `cp`. The only runtime in this kit — the AIo
reference linter — is Python because AIo is Python, and the
constitution's Article 2 binds the kit to upstream fidelity.

The concrete cost of the kit-as-files shape is that adopters do more
work on day one: they read a README, edit a few placeholders, delete
templates they do not need. That cost is roughly ten to fifteen
minutes. The payoff is an adopter who knows what landed in their
repository and why — the harness-economy condition the manifesto's
first pillar calls out directly.

## What this means in practice

Proposals to add a CLI, a generator, a scaffolder, or an installer
to the kit **should** be declined on Article 1 grounds — the kit is
files, not a tool. Proposals to add helper scripts beyond the
vendored linter **should** be declined on Article 2 grounds —
upstream AIo is the only source of executable content.

The kit *will* grow templates and prose as adoption surfaces real
gaps. It **will not** grow machinery.

## See also

- [`../../constitution.md`](../../constitution.md) — Article 1 binds
  the kit to files-not-tools shape; Article 3 binds the kit to
  adopter-first content discipline.
- [`../../README.md`](../../README.md) — the public landing page.
- [`../../.ai-forward/PRINCIPLES.md`](../../.ai-forward/PRINCIPLES.md)
  — the AI-Forward manifesto whose harness-over-agent thesis is the
  root argument.

## Not this document

- **The adoption procedure** — see
  [`../../ADOPT.md`](../../ADOPT.md).
- **The constitution articles themselves** — see
  [`../../constitution.md`](../../constitution.md).
