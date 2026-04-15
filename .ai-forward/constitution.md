---
# EDIT: replace bracketed placeholders with your project's values.
title: "[Project name] Constitution"
description: "The immutable principles governing [project name] — three pre-filled articles grounded in AIo and the AI-Forward manifesto, plus two slots for project-specific commitments."
type: constitution
status: draft
audience: both
tags: [constitution, governance, ai-forward]
related:
  - PRINCIPLES.md
ai_context: |
  The load-bearing governance document for [project name]. Three
  pre-filled articles bind the project to harness discipline, additive
  evolution of its AIo-claimed documents, and the five-pillar conduct
  rules for agents editing the repository. Articles 4 and 5 are slots
  for project-specific commitments (data handling, irreversibility,
  supply-chain, deployment geography — whichever apply). Specs, runbooks,
  and how-tos cite articles via `constitutional_basis:`.
retrieval_hooks:
  - "What rules govern this project?"
  - "What is this project's position on agent conduct?"
  - "Which article addresses schema evolution?"
  - "What constitutional basis applies to agent edits?"
version: "0.1.0"
amendments: []
# EDIT: list the humans or teams who drafted and reviewed this constitution.
authored_by: ["[add author]"]
reviewed_by: ["[add reviewer]"]
# EDIT: populate the provenance block before advancing status past `draft`.
provenance:
  editorial_responsibility:
    responsible_party: "[team or organisation]"
    contact: "[contact email]"
    jurisdiction: "[ISO country code or region, e.g. EU, US, GB]"
aio_version: "0.2.0-wip"
---

# [Project name] Constitution

This constitution is the load-bearing governance document for
[project name]. Every specification change, every runbook, and every
how-to in this repository is subordinate to the articles below. RFC 2119
keywords (**MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, **MAY**)
carry their standard meaning.

## Article 1 — Harness over agent

[Project name] **MUST** treat its context files, documentation, tool
interfaces, and IPC boundaries as the harness on which agents and
contributors operate. The harness is the primary engineering surface;
the choice of agent or model is not.

A change to the project **MUST NOT** optimise for a specific agent's
capabilities at the expense of harness quality. Every change **SHOULD**
survive substitution of one agent or model for another.

Context files **MUST** earn their place by containing information an
agent cannot infer from the code itself. Restatements of the directory
tree, `package.json`, or framework defaults **MUST** be removed when
found.

## Article 2 — Additive, non-breaking document evolution

The project's AIo-claimed documents **MUST** evolve additively within a
major AIo version. A document declaring `aio_version: "0.2.0-wip"`
**MUST** remain parseable and conforming under future v0.2.x linter
versions.

Breaking changes to document schemas inherited from AIo are governed
upstream by [AIo Article 3 — Additive, non-breaking schema
evolution](https://forgejo.wanderingmonster.dev/WanderingMonster/AIo/src/branch/main/constitution.md).
Adopting a new major AIo version is a deliberate migration, not a
unilateral rewrite.

New fields in this project's own documents **MUST** be introduced as
optional before any are promoted to required. Promotion **MUST** be
accompanied by a default-inference path that keeps existing documents
parseable.

## Article 3 — Agent conduct

An agent working on this repository **MUST** read
[`PRINCIPLES.md`](PRINCIPLES.md) and apply its five pillars (context
economy, spec-driven development, harness engineering, security by
pattern, typed documentation and trace hygiene) to every edit.

In particular:

- The agent **MUST NOT** introduce untyped surfaces. Every new document
  carries AIo frontmatter; every new IPC or tool boundary carries a
  typed schema.
- The agent **MUST NOT** restate information the code, the directory
  tree, or an upstream specification already makes available. (The
  ETH / Gloaguen finding, arXiv:2602.11988.)
- The agent **MUST** declare trust-class tags on runbook steps it
  authors, and **MUST NOT** author a runbook whose session composition
  violates the Rule of Two without naming a compensating pattern
  (`dual-llm` or `camel`).
- The agent **MUST** raise ambiguities as open questions (recorded in
  `OPEN_QUESTIONS.md` or equivalent) rather than resolve them by
  guessing.
- The agent **SHOULD** commit atomically with conventional messages and
  **SHOULD** cite the article or pillar that justifies a non-obvious
  change in the commit body.

<!-- EDIT: Articles 4 and 5 are slots. Replace each block with a rule
your project actually needs. Common candidates: data handling / PII
boundaries, irreversibility gates on production writes, deployment
geography, supply-chain posture (SLSA / sigstore / in-toto), licence
and attribution requirements, on-call and escalation. Delete an article
entirely if your project does not need a fifth — three articles is a
valid constitution. Use RFC 2119 keywords. -->

## Article 4 — [add your own]

[Describe a project-specific rule here. Example:
"The system **MUST NOT** transmit customer PII to third-party LLM
providers. Agents **SHOULD** prefer on-device or self-hosted models
for PII-adjacent tasks."]

## Article 5 — [add your own]

[Describe a second project-specific rule here. Example:
"Any change that moves a trust boundary (new IPC command, new external
tool, new data source) **MUST** receive human review regardless of
code-change size, and the commit message **MUST** cite the security
pattern the new boundary implements."]

## See also

- [PRINCIPLES.md](PRINCIPLES.md) — the AI-Forward five-pillar manifesto
  cited by Article 3.
