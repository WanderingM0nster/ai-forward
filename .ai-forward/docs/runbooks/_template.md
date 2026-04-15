---
# EDIT: rewrite the title, description, and the worked example to match
# your runbook. Keep the frontmatter shape and the trust-class tags.
title: "Runbook: [one-line imperative — e.g. Export filtered records to external bucket]"
description: "[One sentence describing what this runbook does and when it applies.]"
type: runbook
status: draft
# Note: `audience: ai` requires at least one trust-class-tagged step
# in the body, or the linter will emit S2. If your runbook has no
# trust-sensitive steps, change this to `audience: both` instead.
audience: ai
tags: [runbook, example]
related: []
ai_context: |
  [Two to three short sentences orienting an agent that retrieved this
  runbook in isolation. What is the job, what is the trust shape, what
  is the outcome on success?]
retrieval_hooks:
  - "How do I [do the thing this runbook does]?"
  - "What is the safe procedure for [trust-sensitive operation]?"
pattern: plan-then-execute
read_only: false
destructive: false
idempotent: false
allowed_tools:
  - Read
  - Bash(git:*)
pause_conditions:
  - step: 4
    reason: "Step 4 crosses the private-data to external-communication boundary ([A][C]). Halt until a human confirms the destination, the row count returned by step 3, and the redaction posture match the caller's intent. The pause exists because this boundary is where Rule-of-Two violations become observable; a harness that skips the pause cannot claim to be enforcing the pattern."
    handoff_to: approver
last_verified: 2026-04-15
constitutional_basis:
  - article-3
provenance:
  editorial_responsibility:
    responsible_party: "[team or organisation]"
    contact: "[contact email]"
    jurisdiction: "[ISO country code or region]"
aio_version: "0.2.0-wip"
---

# Runbook: [title]

<!-- EDIT: the body below is a worked example demonstrating the five
mandatory sections, trust-class tags ([A], [B], [A][C]), and a
trust-boundary pause. Replace the scenario (exporting filtered records)
with yours. Keep the section structure and keep trust-class tags on
every step that touches private data, untrusted input, or external
communication. -->

## Pre-conditions

- [ ] The caller has named the target dataset and the external
      destination explicitly in the request.
- [ ] The filter expression has been passed in as a discrete field, not
      concatenated into other text.
- [ ] You are running under a harness that implements the declared
      `pattern: plan-then-execute`. Refuse to execute otherwise.
- [ ] The destination credentials are available to the harness and
      scoped to write-only on the target prefix.

## Steps

### Step 1 — `[B]` Parse the filter expression

**Action:** Read the caller-supplied filter expression and parse it
into an abstract syntax tree using the project's schema-validated
parser. Do **not** evaluate it yet. This step is `[B]` because the
filter is untrusted user-supplied text.

**Validation:** The parser returns a tree with no free-form string
nodes. Any parser error aborts the runbook — do not retry with
relaxed parsing.

### Step 2 — Validate the filter against the allow-list

**Action:** Check every field referenced by the parsed filter against
the project's query allow-list. Reject filters that reference fields
not on the list, including any `*`/wildcard expansions. (No trust
class — this is pure logic against a committed schema.)

**Validation:** Every field in the filter appears in the allow-list
and carries a non-`*` operator.

### Step 3 — `[A]` Read matching records

**Action:** Execute the validated filter against the private dataset.
Return the matching row set to memory. Do **not** stream externally.
This step is `[A]` — it reads private data.

**Validation:** The result count is within the harness's configured
maximum (default: 100k rows). If the count exceeds the maximum, abort
and route the request through the bulk-export runbook instead.

### Step 4 — `[A][C]` Export the record set to the external destination

**Action:** Write the record set to the external destination named in
the pre-conditions. Apply the project's redaction policy before write.
This step is `[A][C]` — it crosses the boundary between private data
read and external communication.

**Pause condition:** Halt before performing the write. Surface to the
approver: the destination URI, the row count from step 3, the
redaction policy that will be applied, and the Rule-of-Two membership
of this session. Proceed only after explicit approval. (See
`pause_conditions[0]` in frontmatter.)

**Validation:** The destination reports a successful write with the
expected record count. The harness records the trace with trust
classes `[A][C]` on this step.

### Step 5 — Emit a completion record

**Action:** Write a completion record to the project's audit log with
the session id, the input filter hash, the output row count, the
destination URI, and the approver's identity.

**Validation:** The audit log contains a record matching the session id.

## Validation

The runbook succeeds if all of the following hold:

1. Every step's local validation passed.
2. The trace records the pause and the approver's decision on step 4.
3. The external destination's reported row count equals step 3's
   returned row count.
4. The audit log contains the completion record.

## Rollback

- **Before step 4 writes:** no external state changed. Discard the
  in-memory record set and the parsed filter. No rollback needed
  beyond releasing the database read handle.
- **After step 4 writes but before step 5 completes:** the external
  destination holds the records but the audit log does not. Run the
  project's orphan-export sweep to reconcile, or delete the exported
  object at the destination (requires a separate destructive runbook).
- **After step 5 completes:** rollback is a new operation, not a
  reversal. Initiate a redaction or deletion request through the
  project's data-lifecycle runbook.

## Failure modes

| Failure | Cause | Fix |
|---|---|---|
| Filter parser rejects input | Caller passed malformed or out-of-schema filter | Return the parser error to the caller; do not retry with relaxed parsing. |
| Allow-list rejects a field | Caller's filter references a non-exportable field | Return the rejected field list; do not silently drop fields. |
| Row count exceeds maximum | Filter is too broad | Abort. Route through the bulk-export runbook, which has a different trust-class profile and pattern. |
| Approver denies step 4 | Destination, row count, or redaction mismatch | Capture the reason in the audit log; close the session without writing. |
| External write fails mid-stream | Network or destination error | The destination may hold a partial object. Step 5 will not run; rollback applies. |
