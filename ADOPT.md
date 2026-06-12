---
title: "Adopting AI-Forward in a brownfield project"
description: "Five-step walkthrough from copying the kit to a lint-clean converted document. Targets existing projects with existing documentation and tooling."
type: howto
status: draft
audience: both
tags: [ai-forward, adoption, brownfield, howto]
related:
  - README.md
  - GREENFIELD.md
  - .ai-forward/README.md
  - .ai-forward/constitution.md
  - .ai-forward/AGENTS.md
ai_context: |
  The brownfield walkthrough for the AI-Forward starter kit. Five
  steps, each a paragraph ending in a concrete command or edit.
  Designed for a project that already has docs, tests, and tooling
  and wants to add a context-economical harness without a rewrite.
retrieval_hooks:
  - "How do I adopt the AI-Forward kit in an existing project?"
  - "What are the five steps of AI-Forward adoption?"
  - "How do I convert an existing doc to AIo format?"
  - "How do I run the AIo linter after adoption?"
not_for:
  - "Starting a new project — see GREENFIELD.md."
  - "The post-adoption guide — see .ai-forward/README.md."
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

# Adopting AI-Forward in a brownfield project

Five steps, roughly fifteen minutes. The endpoint is one existing
document in your repository, converted to AIo format, passing the
reference linter with zero errors. Everything else — constitutions
bedding in, runbooks gaining trust-class tags, traces getting
analysed — happens over the weeks after.

## Steps

1. **Copy `.ai-forward/` into your repo root.** The kit is a single
   directory; nothing else moves. From a sibling clone of the kit:

   ```bash
   cp -r /path/to/ai-forward-kit/.ai-forward .
   ```

   After this step you have `.ai-forward/README.md`,
   `.ai-forward/constitution.md`, `.ai-forward/AGENTS.md`,
   `.ai-forward/PRINCIPLES.md`, a `docs/` tree of templates, and the
   vendored linter at `.ai-forward/tools/aio-lint.py`. Read
   `.ai-forward/README.md` for the inventory.

2. **Edit [`.ai-forward/constitution.md`](.ai-forward/constitution.md).**
   Replace bracketed placeholders with your project's name, authors,
   and `editorial_responsibility`. Articles 1–3 are pre-filled and
   defensible for most projects. Articles 4 and 5 are slots —
   replace them with rules your project actually needs (data
   handling, irreversibility, deployment geography, supply-chain
   posture), or delete article 5 entirely. Three articles is a valid
   constitution.

3. **Edit [`.ai-forward/AGENTS.md`](.ai-forward/AGENTS.md).** Delete
   every subsection that does not apply. Fill the remaining
   subsections with *non-inferable* conventions — tool choices and
   build commands that differ from framework defaults, named humans
   to escalate to, conventions the agent cannot infer from the code
   itself. A three-subsection `AGENTS.md` is fine; a comprehensive
   one that restates your directory tree is worse than no file.

4. **Pick one existing document and convert it to AIo.** Any type,
   any doc. Use the closest-matching template in
   `.ai-forward/docs/` as a guide: copy its frontmatter block into
   your document, fill in the required fields, and restructure the
   body if necessary. If the document is a runbook, add trust-class
   tags (`[A]`, `[B]`, `[C]`) to the steps that touch private data,
   untrusted input, or external communication. If it mixes types,
   split it before continuing — a runbook that explains its own
   motivation wants to be both a runbook and an explanation. Keep the
   template's `aio_version` field — it is the ignition key that switches
   validation on; a document without it is silently skipped by the
   linter.

5. **Run the linter on that document.** Expect zero errors.

   ```bash
   pip install pyyaml jsonschema
   python .ai-forward/tools/aio-lint.py path/to/converted/doc.md
   ```

   Fix any errors before moving on. Warnings can be deferred, but
   read them — `B3` (dangling `related` paths) and `CB1` (missing
   constitution articles) usually flag real issues. See
   [`.ai-forward/README.md`](.ai-forward/README.md) for exit-code
   semantics and recommended linter posture in CI.

## Over the next week

- Convert one more document per day. Favour the documents agents
  actually retrieve — runbooks, howtos, and frequently-cited
  references first; explanation documents later.
- When you convert a runbook, add a `pattern:` value and at least
  one `pause_conditions` entry tied to a trust-class-tagged step.
  A runbook with no pause is either trivial or undercooked.
- Let the constitution's articles 1–3 bed in for a week before
  reaching for articles 4 and 5. Most projects find that the two
  optional articles write themselves once real usage surfaces the
  commitments that matter.
- Add `--strict` to the linter invocation in CI once every
  converted document passes without it. This promotes warnings to
  errors in the exit code — worth doing as soon as your tree
  tolerates it.

## See also

- [`README.md`](README.md) — what this kit is and who it is for.
- [`GREENFIELD.md`](GREENFIELD.md) — the variant for new projects.
- [`.ai-forward/README.md`](.ai-forward/README.md) — the post-adoption
  guide, read after copying the kit in.
- [`.ai-forward/constitution.md`](.ai-forward/constitution.md) — the
  constitution template you edit in step 2.
- [`.ai-forward/AGENTS.md`](.ai-forward/AGENTS.md) — the AGENTS file
  you edit in step 3.

## Not this document

- **Greenfield adoption** — see [`GREENFIELD.md`](GREENFIELD.md). The
  steps are similar; step 4 differs materially.
- **The post-adoption guide** — see
  [`.ai-forward/README.md`](.ai-forward/README.md). That file is read
  after copying the kit; this one is read before.
- **The five-pillar philosophy** — see
  [`.ai-forward/PRINCIPLES.md`](.ai-forward/PRINCIPLES.md).
