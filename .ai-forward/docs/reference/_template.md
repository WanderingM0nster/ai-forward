---
# EDIT: rewrite the title and description to name the thing this
# reference documents. References are lookup targets — short, stable,
# factual, no narrative, no open questions.
title: "[Name of the thing being documented] — Reference"
description: "[One sentence naming the subject and the kind of facts recorded here — schema, flags, enum values, field definitions, etc.]"
type: reference
status: draft
audience: both
tags: [reference]
related: []
ai_context: |
  [Two to three short sentences. What object or API does this document
  cover? Where does it live in the system? Keep this under ~150 tokens.]
retrieval_hooks:
  - "What fields does [the thing] have?"
  - "What values are valid for [the field]?"
# EDIT: if this reference documents an external system, declare
# `applies_to` and `last_verified` so staleness is visible. For an
# internal decision doc, these fields are usually unnecessary — the
# doc itself is the source of truth.
# applies_to: "<system>@<version>"
# last_verified: 2026-04-15
constitutional_basis:
  - article-2
provenance:
  editorial_responsibility:
    responsible_party: "[team or organisation]"
    contact: "[contact email]"
    jurisdiction: "[ISO country code or region]"
aio_version: "0.2.0-wip"
---

# [Subject] Reference

<!-- EDIT: references are tables, schemas, and enumerations. No
narrative, no motivation, no "why we chose this." Move any of that
into an `explanation` document. AIo forbids `## Open questions` on
reference documents (conformance rule T4) — a reference must be
authoritative. -->

## Summary

[One paragraph — what is this, and what does a reader look up here.
A reader arriving via search should know within five seconds whether
this is the right table to scan.]

## [First facts table]

| Field | Type | Required | Notes |
|---|---|---|---|
| `[name]` | `[type]` | yes / no | [Short, stable fact.] |
| `[name]` | `[type]` | yes / no | [Short, stable fact.] |

## [Second facts section]

[Use as many sections as needed. Prefer many short sections over one
long section — AIo's chunking guidance aligns with ~512-token
retrieval chunks. Every H2 should be self-orienting.]

## See also

<!-- EDIT: delete this section if `related:` stays empty. -->
