---
# EDIT: rewrite the title, description, and body to match your task.
title: "How to [do a specific, named task]"
description: "[One sentence naming the task and the end-state a reader reaches by following it.]"
type: howto
status: draft
audience: both
tags: [howto]
related: []
ai_context: |
  [Two to three short sentences. What job is this guide for, who is
  the reader, what do they already have in place? Keep this under
  ~150 tokens.]
retrieval_hooks:
  - "How do I [do the task]?"
  - "What is the procedure for [edge case]?"
not_for:
  - "[A wrong reason to use this doc — see <pointer to the right doc>]"
constitutional_basis:
  - article-3
provenance:
  editorial_responsibility:
    responsible_party: "[team or organisation]"
    contact: "[contact email]"
    jurisdiction: "[ISO country code or region]"
aio_version: "0.2.0-wip"
---

# How to [do the task]

<!-- EDIT: Howtos assume the reader knows why they want the result and
has the prerequisites. If you find yourself explaining motivation or
background, that content probably belongs in an `explanation` document —
split it out. -->

## Prerequisites

- [State a checkable precondition.]
- [State another. Leave this list short; howtos trust the reader.]

## Steps

1. **[Name the first step as an imperative.]** [One or two sentences
   describing the action. End with a concrete command or edit where
   possible.]

2. **[Second step.]** [As above. If a step is long enough to need
   sub-steps, consider whether the task is actually a runbook.]

3. **[Third step.]** [Continue as needed.]

## Verify

[Describe how the reader confirms the end-state. One or two
checkable assertions — a command's exit code, a file that now exists,
a UI state that is visible.]

## See also

<!-- EDIT: delete this section if `related:` stays empty. Otherwise add
one line per entry in `related:`, each with a short reason for the link. -->

## Not this document

- **[Echo the `not_for:` entry in prose.]** — [Name the right document
  to reach for instead.]
