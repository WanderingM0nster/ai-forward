---
title: "AIo requalification roadmap — Stages R, Q, U"
description: "Insert-before-Stage-1 repair plan restoring truth, gates, and custody across AIo and ai-forward, with per-substage Claude Code effort levels. Verified against a6d8abd / 844c7ce, 2026-06-12."
type: reference
status: draft
audience: both
tags: [aio, ai-forward, roadmap, requalification, v0.3, effort-levels]
related:
  - aio-ai-forward-v0_3-roadmap.md
  - claude-code-foundation-prompt-v2.md
aio_version: "0.2.0"
ai_authored: true
human_reviewed: 2026-06-12
provenance:
  editorial_responsibility:
    responsible_party: wandering-monster
    contact: info@wanderingmonster.dev
    jurisdiction: EU
---

# AIo requalification roadmap — Stages R, Q, U

This document inserts three stages **before** resuming Stage 1 of
`aio-ai-forward-v0_3-roadmap.md`. It exists because an audit on
2026-06-12 found that several states the repos assert are not true,
and several gates the repos rely on do not gate. The v0.3 tracker
remains authoritative for everything downstream of Stage U; on merge,
these substages should be inserted into the tracker and the rollup
table rebased.

Verified baselines: AIo `a6d8abd` (forgejo), ai-forward `844c7ce`
(forgejo). If the palladium instance is canonical and has moved past
these hashes, re-verify every finding before executing (see R.0).

## Findings inventory (evidence base)

| # | Finding | Evidence |
|---|---------|----------|
| 1 | Release workflow fails at step (a)/(a′): CI installs only `pyyaml pytest`; linter and parity check `sys.exit(2)` without `jsonschema` | `.forgejo/workflows/publish-schema.yml:46`; `tools/aio-lint.py:31-34` |
| 2 | Release workflow fails at step (c)/(d) for the next tag: schema filename is `0.2.0`, check (c) asserts tag↔filename major.minor match, step (d) attaches `aio-<tag>.json` | workflow steps (c),(d); `schemas/aio-0.2.0.json` |
| 3 | `schemas/` did not exist at tag `v0.2.0`; the 0.2.0-named schema was never part of the 0.2.0 release | `git ls-tree v0.2.0` |
| 4 | Constitution Article 6 (pyyaml-only, single-file) violated by linter at HEAD; `version: 1.0.0`, `amendments: []` | `constitution.md:139`; `tools/aio-lint.py:31` |
| 5 | v0.3 tracker contradicts AIo HEAD: 0.5/0.6 unchecked but landed (`3648608`, `3668f76`); 0.4.1 open but "voided" (`a6d8abd`) | tracker checkboxes; AIo log |
| 6 | Three divergent linters circulate: AIo HEAD (403 ln, jsonschema), kit-vendored (579 ln, pre-Stage-0.5, no jsonschema), skill-example copy (unverified) | `wc -l`; `grep -c jsonschema` |
| 7 | Stale dependency claims in adopter-facing surfaces: README "single-file", quickstart step 5 runs without install line, `llms.txt` "pyyaml only" | `README.md:89,101-107`; `llms.txt` |
| 8 | CHANGELOG `[0.2.0]` still marked "In-progress"; Stages 0.1–0.6 unrecorded | `CHANGELOG.md:15` |
| 9 | Five manifesto↔spec drifts live: `type: spec` + `approved/implemented` statuses (l.85); "five types, no others" (l.201) vs seven; mandatory `authored_by`/`reviewed_by`/`reviewed_at` (l.215) vs T6 and absent field; manifesto itself untyped; linter silently passes frontmatter-less files | `ai-forward-coding-principles-v2.md`; schema enums |
| 10 | Fixture coverage: 13 of 34 linter rule codes have fixtures; all v0.1-era codes (B1–B4, F1–F10, P1–P3, PC1–PC2, T1–T4) uncovered | code grep vs `tools/tests/fixtures/` |
| 11 | Raw `jsonschema` error strings reach adopters ("False schema does not allow ['alice']") | linter output on T6 fixtures |
| 12 | Host custody undeclared: binding docs link forgejo/WanderingMonster; maintainer-stated canonical is palladium/palladium-dragon, which is robots-blocked and absent from agent allowlists | `CLAUDE.md` related links |
| 13 | ~13.3 MB of `.mp4` in the spec repo | `du -h assets/` |

One suspected drift dissolved on inspection: SPEC F5's status enum and
the schema's conditional enums agree exactly. Recorded so it is not
re-raised.

## Effort-level vocabulary

Effort level is a cost/care setting for Claude Code, not a measure of
importance. The completion gate (CLAUDE.md Article 2 plus parity, plus
conformance once Stage Q lands) applies at every level.

| Level | Claude Code settings | Review gate | Use for |
|-------|----------------------|-------------|---------|
| E0 — Mechanical | fast tier model or default model at `/effort low`; batchable; fixture/doc-sync subagents may pin `effort: low` in frontmatter | Self-review + gates | Text sync, checkbox sync, regeneration of vendored copies, fixture backfill from existing patterns |
| E1 — Standard | default model, `/effort medium` | Self-review + gates | CI workflows, `--profile` plumbing, error-message mapping, conformance runner |
| E2 — Careful | strongest available model, `/effort high`, **plan mode before edits** | Human reviews diff before commit | Constitution amendment, SPEC/manifesto edits, schema file changes, new rule codes |
| E3 — Decision memo | `/effort max` for analysis; **no implementation** | Human decides via decision-memo format (v1 prompt) | Canonical host, schema-version semantics, anything reopening a settled decision |

Substage sizes: S ≈ one sitting, M ≈ one session, L ≈ multi-session.

## Stage R — Requalification (truth, gates, custody)

Goal: every asserted state true; every gate actually gating; one
declared home. Nothing ships, tags, or launches while Stage R is open.

### R.0 Host parity and custody declaration — E3, S, human-led
Decide which instance is canonical (palladium vs forgejo) and which is
mirror; verify the mirrors match; add the canonical host's domains to
agent network allowlists or designate forgejo the agent-facing mirror.
Agent drafts a short custody note (one reference doc, linked from both
READMEs) and fixes every cross-repo URL in CLAUDE.md, the foundation
prompt, and the tracker to match the decision.
**Done when:** one documented answer to "where does each project
live"; all binding-doc links resolve to it; agents can fetch it.
**Status:** done (2026-06-12) — canonical host = palladium (SSH :29444); both repos relocated to `~/Code`; forgejo retained as a live push-mirror (not decommissioned).

### R.1 Constitution amendment — Article 6 dependency clause — E2, S
Amend Article 6 to permit `jsonschema` as a second runtime dependency
and to name `schemas/aio-<version>.json` as a runtime input of the
linter; bump constitution `version` 1.0.0 → 1.1.0; append an
`amendments:` entry citing tracker substage 0.5 as rationale. Keep the
600-line ceiling and the simplification rule. Human ratifies the diff
before commit; `ratified_at` semantics per SPEC.
**Done when:** linter behaviour and constitution text agree; lint
passes on the amended constitution.
**Status:** done — AIo@7cc947c (amendment A1).

### R.2 Truth-sync commit — E0, S
Close CHANGELOG `[0.2.0]` (remove "In-progress"; stamp date) and add
an Unreleased section recording Stages 0.1–0.6 and the 0.4.1 voiding.
Fix README linter description and quickstart step 5 to state
`pip install pyyaml jsonschema` (or the R.3 outcome). Fix `llms.txt`
tooling paragraph. Grep both repos for "pyyaml only", "single-file",
and "350-line" and correct every instance.
**Done when:** no document asserts a false fact about the system.
**Status:** done — AIo@20ddb8d.

### R.3 Release-workflow repair — E3 memo then E1 implement, M
First a one-page decision memo: schema versioning semantics for the
0.3 cycle — rename `aio-0.2.0.json` → `aio-0.3.0.json` at cycle start
(with `$id` bump) versus publish-time copy/alias. Then implement the
decision; add `jsonschema` to every CI install line; add a
`workflow_dispatch` dry-run path that executes steps (a)–(c) plus a
no-upload simulation of (d), so the pipeline can be proven green
without tagging.
**Done when:** dry-run job green end-to-end on main.
**Status:** done — AIo@d1e3064; publish-schema dry run GREEN on the palladium runner (run #2).

### R.4 Per-push CI — E1, S
New workflow on push/PR to main: lint `--strict` over the CI scope
(`*.md schemas/ examples/`), pytest, parity check, with `jsonschema`
installed. Distinct from the tag-triggered publish workflow.
**Done when:** a deliberately broken doc on a branch fails CI.
**Status:** done — AIo@2a64ab4; first ci run green.

### R.5 Tracker re-sync — E0, S (ai-forward repo)
Check 0.5 and 0.6 with AIo commit hashes (`3648608`, `3668f76`);
record 0.4.1 as voided with rationale and hash (`a6d8abd`); insert
Stages R/Q/U; rebase the rollup table. Cross-link per CLAUDE.md.
**Done when:** tracker, AIo log, and reality agree.
**Status:** done — this commit.

### R.6 Linter unification and drift guard — E1, M
Regenerate `.ai-forward/tools/aio-lint.py` and AIo's
`examples/skill-example/scripts/aio-lint.py` from AIo HEAD, each with
a provenance header (source repo, commit, date, "vendored — do not
edit"). Add a CI check in each repo comparing the vendored copy's
`SPEC_VERSION`/hash against the declared pin. Document the vendoring
protocol in the kit README, including the new dependency story for
kit users.
**Done when:** one linter implementation exists with pinned, verified
copies; drift fails CI.
**Status:** stretch; not started.

### R.7 Manifesto reconciliation — E2, M, human review
Fix the five drifts in `ai-forward-coding-principles-v2.md` and
propagate verbatim to the kit's vendored `PRINCIPLES.md`:
Pillar 2 prescribes `type: reference` with a `spec` tag and existing
statuses (a first-class `spec` type is deferred until dogfooding
argues for it — consistent with the settled-decisions register);
Pillar 5 provenance points at `provenance.editorial_responsibility`
as it exists, with `reviewed_at` either dropped or raised as an E3
memo to add to the schema; "five document types, no others" restated
against the current seven with the inbox caveat. Add AIo frontmatter
to the manifesto itself. Update the "five pillars" phrasing anywhere
it has drifted.
**Done when:** following PRINCIPLES.md literally produces documents
the linter accepts; the manifesto lints clean.
**Status:** not started.

### R.8 Missing-frontmatter warning — E2, S
New warning code (next free F-number) for `.md` files in linted scope
with no frontmatter, with a documented suppression mechanism for
vendored/foreign files. Conformant and violating fixtures in the same
commit; SPEC conformance-rules section gains the code (spec surface —
pause and ask before landing).
**Done when:** an untyped root doc warns; vendored files can be
exempted explicitly rather than silently.
**Status:** not started.

**Stage R exit criterion:** dry-run release green; per-push CI green;
tracker/repos/reality agree; both repos lint clean including the
manifesto; no stale claims grep-able.

## Stage Q — Correctness floor

Goal: "correct" is mechanical for every rule, not just the v0.2 delta.

### Q.1 Fixture backfill for uncovered codes — E0/E1, L, parallelisable
One violating and one conformant fixture per uncovered code (B1–B4,
F1–F10, P1–P3, PC1–PC2, T1–T4), registered in the pytest expectations
and the parity check. Suitable for batch subagents pinned to low
effort; spot-check a sample at E1.
**Done when:** every code in the linter has at least one fixture pair.

### Q.2 Error-message humanisation — E1, M
Map raw jsonschema validator messages to rule-coded, field-pathed,
actionable text (e.g. T6: "`authored_by` is constitution-only; use
`provenance.editorial_responsibility` on a howto"). Land **before**
Q.3 freezes `.expected.json`, so good messages become the contract
rather than legacy strings.
**Done when:** no raw validator phrasing reaches output; messages
asserted by fixtures.

### Q.3 Resume tracker Stage 1 as written — E1 (1.5 at E2), L
Execute tracker 1.1–1.5 unchanged: `conformance/` layout, fixture
port, zero-config runner wired into per-push CI, autofill contract
fixtures, RUNNER-SPEC.md.
**Done when:** tracker Stage 1 success criteria met; conformance
suite, not the linter, defines correct.

## Stage U — Usable by a stranger (gates v0.3.0-alpha)

Goal: a first adopter gets value with nobody in the room.

### U.1 `--profile` in the linter — E2, M
Implement `--profile passthrough|solo|team|regulated` driven by the
schema's `x-aio-profile-level` annotations; fixtures per profile;
reconcile the solo-field discrepancy between tracker 0.3 (type,
title) and PROFILES.md (type, title, aio_version) in the same change;
sync SPEC and PROFILES.md.
**Done when:** a three-field document lints clean at `--profile solo`
and fails at `team`; docs agree on the field sets.

### U.2 Cold quickstart test — E1 + human, S
A person or fresh agent session follows README's five-minute
quickstart on a repo the maintainer has never touched, timed. Fix
whatever breaks; record the honest time.
**Done when:** zero → lint-clean converted doc in ≤15 minutes using
only the README.

### U.3 Tag v0.3.0-alpha and mirror — E1, S, human executes push/tag
Run the proven pipeline for real; publish the schema artifact; stand
up the GitHub mirror and an archival snapshot so the spec is durable
and citable. Remaining distribution work (landing page, positioning
pieces) stays in the tracker's later stages.
**Done when:** alpha tag exists, published by a green pipeline, spec
fetchable at a durable URL.

After Stage U, resume the v0.3 tracker at Stage 2 (library factoring)
unchanged.

## Decisions for the human

- R.0 canonical host and allowlist policy.
- R.3 schema versioning semantics (rename vs alias).
- R.7 whether `reviewed_at` enters the schema or leaves the manifesto.
- R.1 ratification of the Article 6 amendment text.

## See also

- [aio-ai-forward-v0_3-roadmap.md](aio-ai-forward-v0_3-roadmap.md) — the authoritative v0.3 tracker this document inserts into.
- [claude-code-foundation-prompt-v2.md](claude-code-foundation-prompt-v2.md) — operating rules and effort policy for executing these stages.
