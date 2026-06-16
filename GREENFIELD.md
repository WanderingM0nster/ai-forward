---
title: "Adopting AI-Forward in a new project"
description: "Five-step walkthrough for projects with no existing documentation. The greenfield variant of ADOPT.md."
type: howto
status: draft
audience: both
tags: [ai-forward, adoption, greenfield, howto]
related:
  - README.md
  - ADOPT.md
  - .ai-forward/README.md
  - .ai-forward/constitution.md
ai_context: |
  The greenfield variant of the AI-Forward adoption walkthrough. Same
  five steps as ADOPT.md, reframed for a project with no legacy docs
  to convert. Differences concentrate at step 4 (write from scratch
  vs. convert) and at the constitution, which can be more opinionated
  without legacy commitments to protect.
retrieval_hooks:
  - "How do I start a new project with AI-Forward?"
  - "What's the greenfield variant of AI-Forward adoption?"
  - "How does greenfield differ from brownfield adoption?"
not_for:
  - "Projects with existing documentation — see ADOPT.md."
  - "The post-adoption guide — see .ai-forward/README.md."
constitutional_basis:
  - article-1
  - article-3
provenance:
  editorial_responsibility:
    responsible_party: wandering-monster
    contact: info@wanderingmonster.dev
    jurisdiction: EU
aio_version: "0.2.0"
---

# Adopting AI-Forward in a new project

Greenfield is the easier case. No legacy documents to reconcile, no
tooling to work around, no directory conventions to respect. The
same five-step walkthrough as [`ADOPT.md`](ADOPT.md) applies; the
differences are concentrated at steps 2 and 4.

## Steps

1. **Copy `.ai-forward/` into your new repo.** Same as brownfield:

   ```bash
   cp -r /path/to/ai-forward-kit/.ai-forward .
   ```

2. **Edit [`.ai-forward/constitution.md`](.ai-forward/constitution.md),
   more opinionated than a brownfield constitution.** Articles 1–3
   are pre-filled. For articles 4 and 5, take the opportunity that a
   new project gives: write the rules you wish every mature project
   had. Data-handling commitments, supply-chain posture, on-call
   ownership, deployment-geography — any of these pass without legacy
   friction. A five-article constitution written on day one usually
   sticks.

3. **Edit [`.ai-forward/AGENTS.md`](.ai-forward/AGENTS.md).** The
   *non-inferable* rule still applies, but there is very little to
   infer yet. Fill in the tools and commands you have decided on, the
   escalation contacts, and leave the file short. Plan to revisit it
   once the project has real conventions worth recording.

4. **Write your first AIo document from scratch.** Pick a type that
   matches the first real work: a `howto` for the first user-facing
   task, a `runbook` for the first automated procedure, a `reference`
   for the first committed schema, an `explanation` for the first
   load-bearing design decision. Copy the matching template from
   `.ai-forward/docs/` and edit. A new project tends to want a
   runbook first — the build-and-deploy loop is usually the earliest
   codifiable procedure. A typical first file is
   `docs/runbooks/build-and-deploy.md`, copied from
   `.ai-forward/docs/runbooks/_template.md`.

5. **Run the linter on the new document.** Expect zero errors.

   ```bash
   pip install pyyaml jsonschema
   python .ai-forward/tools/aio-lint.py docs/runbooks/build-and-deploy.md
   ```

## Over the next week

- Add one document per feature, not one document per day. A
  greenfield project's document count tracks its feature count; keep
  them in step.
- Add `--strict` to the linter in CI from the first day. Greenfield
  projects have no legacy warnings to defer; start clean.
- Revisit the constitution at the first minor version bump. A new
  project that amends its constitution within the first month is
  learning — one that cannot is frozen.

## See also

- [`README.md`](README.md) — what this kit is and who it is for.
- [`ADOPT.md`](ADOPT.md) — the brownfield variant. Step 4 is the
  only substantial difference.
- [`.ai-forward/README.md`](.ai-forward/README.md) — the post-adoption
  guide.
- [`.ai-forward/constitution.md`](.ai-forward/constitution.md) — the
  constitution template edited in step 2.

## Not this document

- **Brownfield adoption** — see [`ADOPT.md`](ADOPT.md).
- **Post-adoption guidance** — see
  [`.ai-forward/README.md`](.ai-forward/README.md).
