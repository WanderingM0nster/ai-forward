---
title: "AI-Forward Starter Kit Constitution"
description: "The immutable principles governing the AI-Forward starter kit itself — distinct from the adopter-facing template at .ai-forward/constitution.md."
type: constitution
status: draft
audience: both
tags: [constitution, governance, ai-forward, kit]
related:
  - README.md
  - ADOPT.md
  - .ai-forward/PRINCIPLES.md
ai_context: |
  The load-bearing governance document for the AI-Forward starter kit's
  own development. Three articles covering kit discipline
  (adopters-copy-files, no CLI or generator), AIo fidelity (upstream
  verbatim, templates exercise only what AIo ships), and adopter-first
  content rules (non-inferable, minimal, deletable). Distinct from the
  adopter-facing constitution *template* at .ai-forward/constitution.md,
  which adopters edit to fit their own projects.
retrieval_hooks:
  - "What rules govern the AI-Forward kit's own development?"
  - "Why is the kit not a CLI or generator?"
  - "How does the kit stay aligned with upstream AIo?"
  - "What can ship in the kit's templates?"
version: "0.1.0"
amendments: []
authored_by: [wandering-monster]
reviewed_by: [wandering-monster]
human_reviewed: 2026-04-15
provenance:
  editorial_responsibility:
    responsible_party: wandering-monster
    contact: info@wanderingmonster.dev
    jurisdiction: EU
aio_version: "0.2.0-wip"
---

# AI-Forward Starter Kit Constitution

This constitution governs the development of the AI-Forward starter
kit itself. It is **separate** from the adopter-facing template at
[`.ai-forward/constitution.md`](.ai-forward/constitution.md), which
adopters copy and edit to govern their own projects. RFC 2119 keywords
(**MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, **MAY**) carry
their standard meaning.

## Article 1 — The kit is files, not a tool

The AI-Forward kit **MUST** ship as a directory of files an adopter
copies. The kit **MUST NOT** ship as, or evolve into, a CLI, a
generator, a scaffolder, or a runtime harness. Adopter integration
happens by copying `.ai-forward/` into the adopter's repo, not by
executing code the kit provides.

The sole executable in the kit **MUST** remain the AIo reference
linter vendored from upstream (see Article 2). Helper scripts, build
steps, and installer flows **MUST NOT** be added.

## Article 2 — AIo fidelity

The kit **MUST** track upstream AIo without modification. The
reference linter at `.ai-forward/tools/aio-lint.py` **MUST** be
vendored byte-identical from the
[AIo repository](https://forgejo.wanderingmonster.dev/WanderingMonster/AIo),
with only a one-line header comment naming the source commit. The
kit **MUST NOT** patch the linter in place; updates **MUST** be
re-vendor operations that replace the file wholesale.

Templates in the kit **MUST** exercise only AIo v0.2.0-wip fields and
rules as shipped. The kit **MUST NOT** introduce new frontmatter
fields, new document types, or new linter rules; open questions
about AIo are recorded and escalated upstream, not resolved locally.

## Article 3 — Adopter-first content discipline

Every file in `.ai-forward/` **MUST** earn its place under three
rules, in priority order:

- **Non-inferable.** Content the agent or adopter cannot reconstruct
  from the adopter's own code, `package.json`, or AIo SPEC.md
  **MUST NOT** appear in the kit. (Per the ETH / Gloaguen finding,
  [arXiv:2602.11988](https://arxiv.org/abs/2602.11988): restatements
  are net-negative.)
- **Minimal and deletable.** Every template in the kit **MUST** be
  deletable by an adopter who does not need it, without breaking the
  rest of the kit. An adopter **MUST** be able to pare `.ai-forward/`
  down to the files their project uses.
- **Brownfield-first.** Templates and guidance **MUST** work on
  existing repositories with existing documentation and tooling.
  Greenfield adoption **SHOULD** be treated as a subset, not a
  parallel code path.

Documents in the kit's own `docs/` tree **SHOULD** cite this
constitution's articles via `constitutional_basis:` where a choice is
load-bearing on one of the articles above.

## See also

- [`README.md`](README.md) — what the kit is and who it is for.
- [`ADOPT.md`](ADOPT.md) — the brownfield adoption walkthrough this
  constitution's Article 3 (brownfield-first) underwrites.
- [`.ai-forward/PRINCIPLES.md`](.ai-forward/PRINCIPLES.md) — the
  AI-Forward five-pillar manifesto. This constitution is a narrow
  governance instrument for the kit; the manifesto is the underlying
  philosophy.
