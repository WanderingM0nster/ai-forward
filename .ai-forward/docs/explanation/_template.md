---
# EDIT: rewrite the title and description to name the idea being
# explained. Explanations are the right home for reasoning, tradeoffs,
# and open questions — the material that does not fit a howto or a
# reference.
title: "[Name of the idea, tradeoff, or decision being explained]"
description: "[One sentence framing the question this document answers — typically 'why <choice>?' or 'how does <idea> work?']"
type: explanation
status: draft
audience: both
tags: [explanation]
related: []
ai_context: |
  [Two to three short sentences. What question prompted this document?
  What does the reader already know? Where does the answer sit within
  the project's decisions?]
retrieval_hooks:
  - "Why did we choose [X] over [Y]?"
  - "How does [mechanism] work under the hood?"
constitutional_basis:
  - article-1
provenance:
  editorial_responsibility:
    responsible_party: "[team or organisation]"
    contact: "[contact email]"
    jurisdiction: "[ISO country code or region]"
aio_version: "0.2.0-wip"
---

# [Idea being explained]

<!-- EDIT: explanations are prose. They motivate, they compare, they
acknowledge tradeoffs. If an explanation starts prescribing steps,
split the steps out as a howto or runbook. If it starts listing
authoritative facts, split those out as a reference. -->

## The question

[Frame the question the rest of the document answers. One short
paragraph. A reader arriving mid-document should know what problem
is under discussion.]

## The reasoning

[Walk through the reasoning. Compare alternatives. Acknowledge what
was traded away. Explanation documents are where 'we chose X because
Y and accepted Z' belongs.]

## What this means in practice

[One or two paragraphs connecting the reasoning back to the code or
to other project documents. Point at the howto, runbook, or
reference that operationalises the decision, if one exists.]

## Open questions

<!-- EDIT: delete this section if there are no open questions.
`explanation` is one of the few AIo types where `## Open questions` is
encouraged — references forbid it (T4), runbooks do not have a place
for it. If an explanation settles into a steady state, the open
questions section shrinks over time. -->

- [A question still under active consideration, with one sentence
  explaining why it remains open.]

## See also

<!-- EDIT: delete this section if `related:` stays empty. -->
