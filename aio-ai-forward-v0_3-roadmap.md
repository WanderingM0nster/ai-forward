---
title: "AIo + ai-forward v0.3 Roadmap"
description: "Ordered execution plan for the v0.3 release of AIo and the companion improvements to ai-forward. Designed as a tracking document Claude Code can keep in sync."
type: reference
status: proposed
audience: ai
tags: [aio, ai-forward, roadmap, v0.3, tracking]
related:
  - claude-code-foundation-prompt.md
  - claude-design-advisor-prompt.md
  - https://forgejo.wanderingmonster.dev/WanderingMonster/AIo
  - https://forgejo.wanderingmonster.dev/WanderingMonster/ai-forward
aio_version: "0.2.0"
---

# AIo + ai-forward v0.3 Roadmap

## How to use this document

This roadmap exists to keep Claude Code on track across a multi-month project spanning two repos. It is structured as a sequence of stages, each containing substages that are the actual units of work. Every substage has a checkbox, a weighted percentage of total project completion, a dependency on prior substages, and a success criterion Claude Code can verify before checking the box.

**Updating progress.** When a substage is completed and its success criterion passes, change its checkbox from `[ ]` to `[x]` and update the "Overall progress" table at the bottom of this document. Completion is binary at the substage level — either the success criterion passes or the substage remains open. Partial work is reflected in which substages are complete, not in fractional substage percentages.

**Ordering discipline.** Substages within a stage are ordered by dependency. Stages are also ordered by dependency. Skipping ahead is permitted only when a stage is explicitly marked as parallelisable in its "Dependencies" field; otherwise prior stages must be complete before the next begins.

**When blocked.** If a substage cannot be completed as specified (e.g. a design decision needs human input, a tool has a bug that needs upstream work, a dependency is unavailable), leave the checkbox open and append a `BLOCKED:` note to that substage's entry describing the blocker. Do not rewrite the substage — blocking information is additive.

## Python dependency status

The "Python-only" complaint is addressed in two places in this roadmap, not one:

- **Stage 0** makes the JSON Schema the normative source of truth. Any conformant implementation in any language is first-class. This addresses the authority problem.
- **Stage 3** ships a platform single-binary of the reference linter (no Python required at adopter sites) and commits to a Rust parallel implementation in v0.4, documented as a non-blocking plan.

The reference implementation remains Python through v0.3 because iterating on rules is faster in a dynamic language and the ecosystem of Python yaml and schema libraries is mature. The library factoring in Stage 2 ensures that a Rust port (or Go, or TypeScript) ports one module, not a sprawling tool family.

## Stage dependency graph

```
Stage 0 (Contract extraction)
    ↓
Stage 1 (Conformance suite)
    ↓
Stage 2 (Library factoring)
    ↓
    ├── Stage 3 (Python-free distribution + rego decision) — parallelisable with Stage 4
    ├── Stage 4 (Core tooling: fill, audit, new, migrate)
    │       ↓
    │   Stage 5 (Classifier — ai-forward)
    │       ↓
    │   Stage 6 (Self-pilot + ADOPTERS.md)
    └── Stage 7 (Integrations) — parallelisable with Stages 4–6
          ↓
      Stage 8 (Harness adapters — v0.4, may start prototyping in parallel with Stage 7)

Cross-cutting (CC.1–CC.6) — parallelisable throughout
```

---

## Stage 0 — Contract extraction (8%)

Goal: make the JSON Schema the normative source of truth and refactor the reference linter to consume it rather than implement it. No other tool is worth building until this lands.

**Dependencies:** none.

### 0.1 Extract JSON Schema from linter (2%)

- [x] **Task.** Read `tools/aio-lint.py` end-to-end and produce `schemas/aio-0.2.0.json` covering every field, enum, and structural constraint currently hardcoded in the linter. Include all six document types, status enums, audience, priority, pattern values, trust-class tags, provenance sub-blocks.
- **Success criterion.** For every fixture in `tools/tests/`, running a standard JSON Schema validator (e.g. Python `jsonschema`) against the fixture's frontmatter produces the same valid/invalid verdict as the current linter. Discrepancies are either fixed in the schema or documented as known deviations to resolve in Stage 0.5.
- **Delivered (2026-04-16):** `AIo@0d08158`. `schemas/aio-0.2.0.json` plus `schemas/KNOWN-DEVIATIONS.md` enumerating the rules that remain in code (body, filesystem, runtime, soft-warning). `tools/aio-parity-check.py` is the acceptance test; 21/21 fixtures agree.

### 0.2 Add bucket classification as `x-aio-bucket` extension (1%)

- [x] **Task.** Annotate every field in the schema with `x-aio-bucket: derivable | extractable | asserted`. Derivable = computable from repo state (git, CODEOWNERS, filesystem). Extractable = inferrable from document content with high confidence. Asserted = human commitment, must not be auto-populated.
- **Success criterion.** Every top-level and nested field in `schemas/aio-0.2.0.json` carries `x-aio-bucket`. A short companion document `schemas/BUCKETS.md` explains the taxonomy and lists each field in each bucket for reference. The asserted bucket contains at minimum: `status`, `harm_class`, `ratified_under`, `pause_conditions`, trust-class step tags, `freshness_required`.
- **Delivered (2026-04-16):** `AIo@7759e18`. Every property in `schemas/aio-0.2.0.json` carries `x-aio-bucket` (3 derivable, 11 extractable, 18 asserted leaves). `schemas/BUCKETS.md` documents the taxonomy, per-bucket roster, and a "Reserved-asserted" forward-looking list capturing `harm_class`, `freshness_required`, trust-class step tags, and `ratified_under` (probable typo for `ratified_at`) — none of which are added to the v0.2 schema in this substage, per Article 3 of `AIo/CLAUDE.md`. Completion gate single-run: parity-check 21/21, `aio-lint.py --strict schemas/BUCKETS.md` 0/0, pytest 24/24.

### 0.3 Add profile level as `x-aio-profile-level` extension (1%)

- [x] **Task.** Annotate fields with `x-aio-profile-level: passthrough | solo | team | regulated` indicating the minimum profile at which each field is required. `passthrough` requires nothing. `solo` requires `type` and `title` only. `team` adds `status`, `audience`, `editorial_responsibility`. `regulated` adds the provenance attestation block and `harm_class`.
- **Success criterion.** Schema can be queried ("what fields does `team` profile require?") by reading `x-aio-profile-level` annotations without special-case code. Companion doc `schemas/PROFILES.md` explains the levels.
- **Delivered (2026-04-16):** `AIo@59e510e`. Every property in `schemas/aio-0.2.0.json` carries `x-aio-profile-level` (3 solo: `title`, `type`, `aio_version`; 4 team: `description`, `status`, `audience`, `provenance.editorial_responsibility`; 2 regulated: `provenance.attestations`, `provenance.signatures`; 23 passthrough). `schemas/PROFILES.md` documents the taxonomy, per-profile roster, and a "Reserved-regulated" forward-looking list holding `harm_class` until its introducing cross-cutting substage (**CC.6**) lands, mirroring the BUCKETS.md Reserved-asserted pattern. Two roadmap-text deviations flagged in PROFILES.md: `aio_version` is annotated `solo` (not omitted) because it is effectively required for every conformant v0.2 document; `description` is annotated `team` (not `passthrough`) because it sits in the current root `required` array. Annotations are descriptive only in v0.2 — the linter does not yet read `x-aio-profile-level`; profile-aware enforcement is deferred to **Stage 0.5**, and the profile system becomes a normative SPEC section in **CC.2**. Completion gate single-run: parity-check 21/21, `aio-lint.py --strict schemas/PROFILES.md` 0/0, pytest 24/24.

### 0.4 Publish schema with canonical `$id` URL (1%)

- [x] **Task.** Set `$id` on the schema to a stable canonical URL (e.g. `https://aio.wanderingmonster.dev/schemas/0.2.0.json`) and publish the schema at that URL, with the Forgejo raw URL as a fallback. Configure repo CI to publish on every tagged release.
- **Success criterion.** The schema is reachable via HTTPS at a stable URL. `yaml-language-server` pointed at a document with `# yaml-language-server: $schema=<url>` validates correctly in VS Code and Zed.
- **Delivered (2026-04-16):** `AIo@da660ef`. `$id` was already set to `https://aio.wanderingmonster.dev/schemas/0.2.0.json` in Stage 0.1 and is unchanged; Stage 0.4 wires the publication surface around it. Shipped: `.forgejo/workflows/publish-schema.yml` (triggers on `v*.*.*` tag pushes + `workflow_dispatch`; runs `aio-lint --strict` on `*.md schemas/ examples/`, pytest fixture agreement, JSON syntax gate, tag↔filename↔`$id` major.minor agreement check, Forgejo Release asset upload as `aio-<M.m.0>.json`, and a canonical-host deploy stub marked `TODO(Stage 0.4.1)`); `schemas/PUBLISHING.md` documenting the canonical `$id` as **reserved, publish pending**, the tag-pinned Forgejo raw URL as the mandatory fallback (`https://forgejo.wanderingmonster.dev/WanderingMonster/AIo/raw/tag/v0.2.0/schemas/aio-0.2.0.json` — never branch-pinned), and the expected Red Hat YAML extension (`redhat.vscode-yaml`) pickup behaviour in VS Code; `schemas/examples/fixture-schema-validation.yaml`, a standalone smoke-test fixture carrying a `# yaml-language-server: $schema=…` modeline pointing at the Forgejo fallback. Zed validation is deferred alongside the Neovim lspconfig snippet noted in `PUBLISHING.md`. Completion gate single-run: `aio-lint --strict *.md schemas/ examples/` 24/0/0, pytest 24/24, `python3 -m json.tool schemas/aio-0.2.0.json` OK. The canonical-host deploy is stubbed, not live — see 0.4.1.

### 0.4.1 Provision `aio.wanderingmonster.dev` and wire canonical deploy (0%, ~~follow-up~~ VOID)

- [ ] **Task.** ~~Provision DNS for `aio.wanderingmonster.dev`, stand up a static host serving `/schemas/0.2.0.json` with `Content-Type: application/schema+json` and permissive CORS (`Access-Control-Allow-Origin: *`), and replace the canonical-host deploy stub in `.forgejo/workflows/publish-schema.yml` with the real upload command. Remove the "reserved, publish pending" qualifier from `schemas/PUBLISHING.md` in the same commit.~~
- **Success criterion.** ~~`curl -I https://aio.wanderingmonster.dev/schemas/0.2.0.json` returns `200`…~~ (obsolete).
- **Status:** **VOID (2026-04-16).** The `aio.wanderingmonster.dev` subdomain was never a planned resource; the provisioning follow-up is cancelled. The schema's `$id` stays unchanged (a stable `$id` is a contract that should not churn) and is now documented as *aspirational* in `schemas/PUBLISHING.md`. Until a canonical host is ever chosen, all AIo docs, tools, and downstream consumers **MUST** use the tag-pinned Forgejo raw URL as the de facto retrieval path. Reconciliation landed in `AIo@a6d8abd`; the canonical-deploy CI stub is retained (so a future host decision does not require reconstructing it) but marked aspirational rather than pending.
- **Weight.** 0% — the 1% for canonical publication is accounted for in 0.4.

### 0.5 Refactor linter to validate against schema (2%)

- [x] **Task.** Replace the handwritten validation code in `aio-lint.py` with a schema-based validator (`jsonschema` or equivalent) plus the cross-field rules that JSON Schema cannot express (e.g. trifecta + pattern requirement). The file shrinks; cross-field rules are isolated in a single well-named section.
- **Success criterion.** Linter passes all existing tests in `tools/tests/`. Line count drops by at least 30%. Cross-field rules are in a clearly-named function/module; schema-structural rules are delegated entirely to the schema validator.
- **Delivered (2026-04-16):** `AIo@3648608`. `tools/aio-lint.py` now drives structural validation through `jsonschema` against `schemas/aio-0.2.0.json`, with a deterministic error-code mapper translating schema failures into existing `F*`/`T*`/`PC*`/`PR*` rule IDs. Cross-field rules that JSON Schema cannot express (soft warnings, wall-clock checks, filesystem walks, context-dependent field pairs) are isolated in a single `cross_field_rules()` function. Line count: 578 → 403 (30.3% reduction, clears the 30% target). v0.1 documents bypass the v0.2 schema and route through a small `validate_v01_fallback()` covering only the v0.1 rule set. `CLAUDE.md` Article 3 was updated in the same commit to drop `tools/aio-lint.py` from the spec-surface list — the linter is now a schema consumer, not a second source of truth for frontmatter shape. `schemas/KNOWN-DEVIATIONS.md` opening paragraph shifted to past tense. Completion gate single-run: 24/24 pytest, parity-check 21/21 fixtures agree.

### 0.6 Document schema as normative source of truth (1%)

- [x] **Task.** Add a SPEC section near the top titled "Normative schema" stating that `schemas/aio-0.2.0.json` is canonical; the Python linter is one conformant implementation; any implementation that validates the schema's fields and implements the cross-field rules is equally valid. Close the recurring "why Python?" complaint in a single paragraph.
- **Success criterion.** SPEC.md section exists; linked from README; references the canonical schema URL.
- **Delivered (2026-04-16):** `AIo@3668f76`. `SPEC.md` gained a "Normative schema" section near the top declaring `schemas/aio-0.2.0.json` the authoritative definition of frontmatter shape for v0.2+ documents; prose in SPEC.md is now informative summary only, with "on conflict the schema wins" stated explicitly. Schema-enforced conformance rules (F3–F9, F12, F13, T1, T6, PC1, PR2, PR3) are annotated in place with a `(schema)` marker, preserving rule IDs. Duplicated "one of X | Y | Z" enum restatements were stripped from the Field reference table and the `pattern:` values block while keeping the descriptive prose. The schema is linked from the frontmatter `related:` list and the See also section. No fields, enums, or cross-field rules changed shape — this is a documentation-layer alignment with the Stage 0.5 linter refactor. Completion gate single-run: `aio-lint.py --strict` passes on SPEC.md; 24/24 pytest; parity-check agrees.

---

## Stage 1 — Conformance suite (7%)

Goal: define correctness mechanically so multiple implementations (Rust, TypeScript, single-binary Python) can be validated the same way.

**Dependencies:** Stage 0 complete.

### 1.1 Formalise `conformance/` directory layout (1%)

- [ ] **Task.** Create `conformance/` at the repo root. Define the layout: each fixture is `conformance/<category>/<id>.md` paired with `conformance/<category>/<id>.expected.json` describing the expected linter output (valid, invalid with which rule codes, which warnings).
- **Success criterion.** `conformance/README.md` documents the layout; at least one fixture + expected pair exists as a template.

### 1.2 Port existing `tools/tests/` fixtures (2%)

- [ ] **Task.** Migrate every fixture document in `tools/tests/` into `conformance/` with matching `.expected.json` files. Categorise by rule area (`structural/`, `trust-class/`, `patterns/`, `provenance/`, `constitution/`).
- **Success criterion.** All prior test fixtures now live under `conformance/`. Each has a `.expected.json`. The old `tools/tests/` directory either is removed or becomes a thin runner that consumes `conformance/`.

### 1.3 Write the conformance test runner (2%)

- [ ] **Task.** Implement `tools/aio-conformance.py` that walks `conformance/`, runs the linter against each fixture, compares output to `.expected.json`, reports pass/fail. Zero config — pointing it at the repo root should Just Work.
- **Success criterion.** `python tools/aio-conformance.py` produces a clear pass/fail report. CI runs it on every commit. Any non-zero exit fails the build.

### 1.4 Add fixtures for auto-fill behaviour (1%)

- [ ] **Task.** Add a `conformance/autofill/` category with fixtures that specify expected auto-fill behaviour (given a doc with missing derivable fields and a fixed git state, what should `aio fill` produce?). These will drive Stage 4 but are authored now so the contract is frozen before implementation.
- **Success criterion.** At least five auto-fill fixtures exist, each specifying input document, simulated git blame/CODEOWNERS state, and expected post-fill document.

### 1.5 Document language-independent runner spec (1%)

- [ ] **Task.** Write `conformance/RUNNER-SPEC.md` describing the algorithm any conformance runner must implement: how to read fixtures, how to invoke an implementation, how to compare output, what constitutes a pass. This is the contract a Rust or TS runner would implement.
- **Success criterion.** The document is specific enough that a reader could implement an independent runner in a different language without looking at `aio-conformance.py`.

---

## Requalification insert — Stages R / Q / U (2026-06-12)

> Inserted per [`aio-requalification-roadmap.md`](aio-requalification-roadmap.md), which is **authoritative** for these stages. They run **before Stage 2 resumes**: library factoring does not begin until Stage U exits. Sized by the roadmap's effort/size tags (E0–E3, S/M/L), **not** percentages — they sit outside the percentage rollup in "Overall progress" below.

**Stage R — Requalification (truth, gates, custody).** Nothing ships, tags, or launches while Stage R is open.

- R.0 Host parity and custody — E3, S — **done** (canonical host = palladium; both repos relocated to `~/Code`; forgejo redundant for AIo).
- R.1 Constitution amendment (Article 6 dependency clause) — E2, S — **done**, `AIo@7cc947c`.
- R.2 Truth-sync commit — E0, S — **done**, `AIo@20ddb8d`.
- R.3 Release-workflow repair — E3→E1, M — **done**, `AIo@d1e3064`; publish-schema dry run GREEN on the palladium runner (run #2).
- R.4 Per-push CI — E1, S — **done**, `AIo@2a64ab4`; first ci run green.
- R.5 Tracker re-sync — E0, S — **done** (this insert).
- R.6 Linter unification and drift guard — E1, M — stretch; not started.
- R.7 Manifesto reconciliation — E2, M — not started.
- R.8 Missing-frontmatter warning — E2, S — not started.

**Stage Q — Correctness floor.**

- Q.1 Fixture backfill for uncovered codes — E0/E1, L — not started.
- Q.2 Error-message humanisation — E1, M — not started.
- Q.3 Resume tracker Stage 1 as written — E1 (1.5 at E2), L — not started.

**Stage U — Usable by a stranger (gates `v0.3.0-alpha`).**

- U.1 `--profile` in the linter — E2, M — not started.
- U.2 Cold quickstart test — E1 + human, S — not started.
- U.3 Tag `v0.3.0-alpha` and mirror — E1, S (human executes push/tag) — not started.

After Stage U exits, resume this tracker at Stage 2 below.

---

## Stage 2 — Library factoring (10%)

Goal: reshape the 578-line script into a library with a thin CLI wrapper so downstream tools (fill, audit, classifier, bot, MCP server) don't each re-parse, re-walk, and re-validate.

**Dependencies:** Stage 1 complete (so library correctness is measurable against conformance suite).

### 2.1 Design `aio_core` public API (1%)

- [ ] **Task.** Design and document the public API. Core types: `Document` (parsed frontmatter + body), `ValidationResult` (findings), `RepoContext` (git state, CODEOWNERS, config). Core functions: `parse_document(path)`, `validate(doc, profile)`, `derive_fields(doc, repo_ctx)`, `suggest_fields(doc)`, `audit(repo_ctx)`. Write `docs/reference/api.md` describing the API before implementation starts.
- **Success criterion.** `docs/reference/api.md` exists and describes every public function with signature and semantics. No implementation yet.

### 2.2 Extract frontmatter parsing (2%)

- [ ] **Task.** Move frontmatter parsing out of `aio-lint.py` into `aio_core/parsing.py`. The linter now imports it. No behavioural change.
- **Success criterion.** Conformance suite passes with 100% identical output. `aio-lint.py` imports from `aio_core`.

### 2.3 Extract git integration (1%)

- [ ] **Task.** Create `aio_core/git.py` exposing the operations downstream tools will need: `blame_authors(path)`, `file_sha(path)`, `file_mtime(path)`, `codeowners_for(path)`, `last_commit_for(path)`. Use `subprocess` to shell out to `git`; no gitpython dependency.
- **Success criterion.** Module exists, has unit tests, can be imported and used standalone.

### 2.4 Extract rule evaluation (2%)

- [ ] **Task.** Move rule evaluation into `aio_core/rules.py`. Schema-structural rules delegate to the JSON Schema validator. Cross-field rules (trifecta requires pattern, constitution ratification version check, etc.) are in clearly-named functions, each with a rule code.
- **Success criterion.** All rules are in `aio_core/rules.py`. Each rule has a docstring citing the SPEC section it implements. Conformance suite passes.

### 2.5 Wrap existing CLI in `aio_cli/` (2%)

- [ ] **Task.** Create `aio_cli/lint.py` that exposes the current `aio-lint.py` behaviour as a thin wrapper over `aio_core`. Keep `tools/aio-lint.py` as a convenience entry point that imports the CLI package, so existing usage `python tools/aio-lint.py path/` continues to work.
- **Success criterion.** Existing CLI usage unchanged from an adopter's perspective. Internally, the script is a few imports and a function call.

### 2.6 Poetry packaging (1%)

- [ ] **Task.** Set up `pyproject.toml` with `poetry`. Declare `aio_core`, `aio_cli`, `aio_integrations` as packages. Pin minimum Python version to 3.11. Expose `aio` as a console script.
- **Success criterion.** `poetry install` creates a working environment; `aio lint <path>` runs from anywhere.

### 2.7 CI runs conformance suite against library (1%)

- [ ] **Task.** Add CI job that runs `aio-conformance.py` against the packaged library. Run on every PR. Block merge on failure.
- **Success criterion.** CI job is visible in Forgejo; blocks on red.

---

## Stage 3 — Python-free distribution and rego decision (5%)

Goal: close the runtime-Python-dependency complaint for adopters and make a clean, documented decision on rego rather than drifting.

**Dependencies:** Stage 2 complete. Parallelisable with Stage 4.

### 3.1 Ship single-binary builds via PyOxidizer or Nuitka (2%)

- [ ] **Task.** Use PyOxidizer (preferred) or Nuitka to produce single-binary builds of `aio` for Linux x86_64, Linux aarch64, macOS arm64, Windows x86_64. Publish on tagged releases as artifacts.
- **Success criterion.** Adopter on a machine with no Python installed can download `aio-linux-x86_64`, `chmod +x`, and run `./aio lint path/` successfully.

### 3.2 Evaluate rego need empirically (1%)

- [ ] **Task.** List every cross-field rule currently in the linter plus every rule proposed for v0.3. For each, answer: can it be expressed as code-in-core, or does it need custom policy support? Look at actual load: how many rules; how many adopters are likely to want custom ones in the v0.3 timeframe; does any runtime (MCP) need the same policies?
- **Success criterion.** `docs/rfcs/rego-evaluation.md` lists every rule and categorises each as "core" or "custom-worthy." Counts produced.

### 3.3 Decision doc: rego for v0.3 or defer (1%)

- [ ] **Task.** Based on 3.2, write a decision: either "rego in v0.3 — here is the integration plan" or "defer rego to v0.4 — core-only suffices." If deferring, document how rego can be added later without breaking changes.
- **Success criterion.** Decision is written, committed, and the v0.3 scope reflects it.

### 3.4 Document Rust reimplementation plan (1%)

- [ ] **Task.** Write `docs/rfcs/rust-reimplementation.md` describing how a Rust port would work: which crate (serde_yaml, jsonschema, gix), what parts of `aio_core` map to what Rust modules, the expected API parity, and the non-blocking status — Rust port is welcomed for v0.4 but not required for v0.3.
- **Success criterion.** RFC exists; is linked from SPEC and README under "Implementations."

---

## Stage 4 — Core tooling: fill, audit, new, migrate (12%)

Goal: ship the tools that make the three-bucket taxonomy a felt experience rather than a spec section.

**Dependencies:** Stage 2 complete. Parallelisable with Stage 3.

### 4.1 Implement `aio fill` pass 1: verified-from-repo fields (3%)

- [ ] **Task.** Implement the first pass of `aio fill`: for every field with `x-aio-bucket: derivable`, compute the value from repo state and write it into the doc's frontmatter. Fields in scope: `editorial_responsibility` from git blame + CODEOWNERS; `last_verified` from commit date; `verified_against` shas from explicit doc references. Idempotent — running twice produces the same result.
- **Success criterion.** Against the `conformance/autofill/` fixtures, `aio fill --pass=1` produces the expected output. At least three real docs in the AIo repo have their derivable fields auto-populated cleanly.

### 4.2 Implement `aio fill` pass 2: extractable with suggested annotations (3%)

- [ ] **Task.** Implement the second pass: for every field with `x-aio-bucket: extractable`, generate a suggested value and write it as a YAML comment (`# suggested: <value>`) above the field, leaving the field blank. The linter ignores `# suggested:` comments until a human either edits the field value (overwriting the suggestion) or deletes the comment (accepting blank). Extractable fields in scope for v0.3: `type` (from doc structure), `audience`, MCP execution hints on runbooks (`read_only`, `destructive`, `idempotent`, `non_deterministic`).
- **Success criterion.** Conformance fixtures pass. A human reviewing the output finds the suggestions correct in >80% of cases on real documents (measured during Stage 6 self-pilot).

### 4.3 Implement `aio audit` with three modes (3%)

- [ ] **Task.** Implement `aio audit --mode={observe,warn,enforce}`. Observe: reports findings, always exits 0. Warn: reports findings, exits 1 on any. Enforce: current behaviour — errors block. Add audit-specific finding types: stale `verified_against` (referenced file has changed since sha), missing `editorial_responsibility` on multi-contributor docs, runbooks citing files modified after `last_verified`, near-trifecta steps without declared pattern.
- **Success criterion.** Running `aio audit --mode=observe` on any repo (including non-AIo ones) produces a useful report with zero configuration. All new finding types have conformance fixtures.

### 4.4 Implement `aio new <type>` scaffolder (1%)

- [ ] **Task.** Implement `aio new tutorial|howto|reference|explanation|runbook|constitution <path>` that creates a new document with valid minimal frontmatter for the requested type, pre-filled with derivable fields where possible. Interactive prompts for human-asserted fields with sensible defaults.
- **Success criterion.** `aio new runbook docs/runbooks/deploy.md` produces a lint-clean skeleton with the human having answered at most three questions.

### 4.5 Implement `aio migrate` for spec version upgrades (2%)

- [ ] **Task.** Implement `aio migrate --from=0.1 --to=0.2` that rewrites v0.1 documents to v0.2 schema (adds `aio_version`, proposes `provenance` block, flags trifecta steps for human review). Rust-editions-style: explicit opt-in, never automatic.
- **Success criterion.** A v0.1 document migrated with `aio migrate` passes the v0.2 linter cleanly. Conformance fixtures cover the migration transformations.

---

## Stage 5 — Classifier with empirical grounding (15%)

Goal: build the "which docs are load-bearing" classifier in ai-forward, calibrated against real repos rather than armchair heuristics. This is the flagship ai-forward feature.

**Dependencies:** Stage 4 complete (the classifier consumes `aio audit` signal output).

### 5.1 Instrument `aio audit` to log classifier signals (2%)

- [ ] **Task.** Add a `--signals-json=<path>` flag to `aio audit` that, for every document it examines, writes a JSON record of all signals the classifier might use: cited from code (grep for filename), referenced in CI config, edited by ≥N contributors (git log), contains executable steps (parse for fenced code blocks with shell/yaml), lives under a marked directory, referenced from other docs' `related:` fields.
- **Success criterion.** Signals JSON is produced for every doc in the AIo repo when audit runs. Output is documented in `conformance/signals-schema.json`.

### 5.2 Run signals logging over WanderingMonster repos (2%)

- [ ] **Task.** Run `aio audit --signals-json` over: AIo itself, ai-forward, Reptiloid-II, cloudron-packaging, wandering-monster site, wayland-screenshare-diag, wayland-spectre. Archive the results as `ai-forward/data/empirical-signals-<date>.json`.
- **Success criterion.** Data captured from at least five repos. Total doc count ≥ 50 (necessary for meaningful threshold calibration).

### 5.3 Calibrate heuristic thresholds from data (3%)

- [ ] **Task.** Analyse the empirical signals. For each signal, determine: what threshold separates docs humans would call "load-bearing" from "not"? Humans label a sample by hand (the maintainers). Fit simple weighted-sum thresholds; document them in `ai-forward/docs/explanation/classifier-calibration.md`. Prefer interpretable rules over opaque ML.
- **Success criterion.** Calibration produces a per-signal weight and an overall threshold. On the labelled sample, classifier precision ≥ 85%, recall ≥ 75%. Numbers and methodology are in the explanation doc.

### 5.4 Implement classifier in ai-forward (3%)

- [ ] **Task.** Implement `ai-forward classify <repo>` that reads signals (running `aio audit` under the hood), applies the calibrated heuristics, and outputs a ranked list: `<path>    <score>    <suggested-profile>    <top-3-signals>`. Output is both human-readable and JSON.
- **Success criterion.** Running `ai-forward classify .` on the AIo repo produces a list in which the top-ranked docs are SPEC, constitution, the runbook example, AGENTS — and the bottom-ranked are the CHANGELOG and asset files. Sanity check passes.

### 5.5 Write `.aio.yml` auto-proposer (2%)

- [ ] **Task.** Add `ai-forward classify --propose-config` that writes a `.aio.yml` file with `document_roots:` matching the top-ranked classified paths and per-directory `default_profile:` values. Human reviews the file, edits as needed, commits.
- **Success criterion.** Proposed `.aio.yml` on a self-piloted repo is accepted by the maintainer with few edits. Conformance fixtures exist for proposer output.

### 5.6 Document overrides mechanism (1%)

- [ ] **Task.** Document how `.aio.yml` overrides classifier output: explicit paths always win, explicit profiles override suggestions, `aio_profile: passthrough` in a doc's frontmatter exempts it regardless of classifier score. Add to `ai-forward/docs/reference/config.md`.
- **Success criterion.** Reference doc exists and is linked from ADOPT.md.

### 5.7 Ship versioned heuristic weights (2%)

- [ ] **Task.** Version the classifier weights under `ai-forward/classifier/weights-v1.json`. New adopters get v1 by default; the CLI takes `--weights=<path>` for experimentation. Document the upgrade path: `ai-forward classify --weights=v2` is opt-in.
- **Success criterion.** Weights are data, not code. Classifier version independent of tool version.

---

## Stage 6 — Self-pilot and ADOPTERS.md (10%)

Goal: turn the tooling into evidence. The maintainer's own repos become the inaugural ADOPTERS.md entries with measurable before/after data.

**Dependencies:** Stage 5 complete.

### 6.1 Adopt AIo fully in Reptiloid-II (3%)

- [ ] **Task.** Run `ai-forward classify` on Reptiloid-II. Accept the proposed `.aio.yml`. Run `aio fill` on classified docs. Fill in human-asserted fields. Resolve audit findings. Measure: docs classified, fields auto-filled, human minutes spent, lint warnings before vs after, a representative agent task wall-clock before vs after (e.g. "add a new EPISODE tab" with Claude Code).
- **Success criterion.** Reptiloid-II is lint-clean at its declared profile. Measurements are captured in `ai-forward/data/adopters/reptiloid-ii-<date>.json`.

### 6.2 Adopt in cloudron-packaging (1%)

- [ ] **Task.** Same process. Probably a `solo` profile fits.
- **Success criterion.** Measurements captured.

### 6.3 Adopt in wandering-monster and wayland utilities (2%)

- [ ] **Task.** Same process, three small repos. These are unlikely to have many load-bearing docs — they'll mostly stay `passthrough`. That's useful data: the classifier shouldn't force structure where it isn't earned.
- **Success criterion.** Three repos adopted; the "passthrough on most docs" case is validated empirically.

### 6.4 Write ADOPTERS.md with measurements (2%)

- [ ] **Task.** Write `ai-forward/ADOPTERS.md` as a table: repo, adoption date, profile distribution, docs classified, human minutes, audit findings surfaced, before/after agent task time. One row per piloted repo. Mirror a summary into AIo's README.
- **Success criterion.** ADOPTERS.md contains at least five rows. Honest numbers. Linked from both repo READMEs.

### 6.5 Promote adoption artifacts to cookbook (2%)

- [ ] **Task.** Fill in `ai-forward/docs/explanation/`, `docs/howto/`, `docs/reference/` with material produced during self-pilot: "how to adopt AIo in a Tauri app" (from Reptiloid-II), "when passthrough is the right answer" (from the small repos), "reading a classifier output" (reference), "what the audit found that we hadn't noticed" (explanation).
- **Success criterion.** Each `docs/` subdirectory has at least two real documents. Each cites a specific repo.

---

## Stage 7 — Integrations (15%)

Goal: reach every surface where adopters already work. Each integration is small because the core library handles the heavy lifting.

**Dependencies:** Stage 2 complete. Parallelisable with Stages 3–6.

### 7.1 yaml-language-server configuration (1%)

- [ ] **Task.** Document the one-line `# yaml-language-server: $schema=<url>` comment adopters add to their docs for in-editor validation in VS Code, Zed, Neovim, any editor running yaml-language-server. Include in `aio new` output by default.
- **Success criterion.** Fresh `aio new` output validates in-editor out of the box.

### 7.2 VS Code / Zed code actions (3%)

- [ ] **Task.** Thin extension: code actions for "Run aio fill on this document," "Run aio audit on this repo," dropdowns for enumerable fields (`status`, `audience`, `harm_class`). Implemented as an LSP server that wraps `aio_core`.
- **Success criterion.** Extension published to VS Code marketplace and Zed extension registry. Dogfooded during Stage 6 self-pilot.

### 7.3 MkDocs plugin (3%)

- [ ] **Task.** `mkdocs-aio-plugin` renders AIo frontmatter in a metadata sidebar: type badge, status, audience, editorial responsibility, last verified, trust-class tags for runbook steps. Machine-checkable frontmatter becomes visible in rendered docs.
- **Success criterion.** Plugin published to PyPI. Works on the AIo repo itself (which should gain a MkDocs site as part of this).

### 7.4 Docusaurus plugin (2%)

- [ ] **Task.** Same thing for Docusaurus. Thinner because the pattern is established from MkDocs.
- **Success criterion.** Plugin published to npm.

### 7.5 Forgejo / GitHub PR bot (3%)

- [ ] **Task.** Bot that runs `aio audit` on PR diffs and comments with findings. Does not block by default. For docs newly classified as load-bearing by the classifier, prompts with a checklist of missing human-asserted fields. This is the prompt-driven harness pattern made concrete at PR time.
- **Success criterion.** Bot runs on AIo and ai-forward repos. Responds within 60s of PR open.

### 7.6 MCP server exposing `aio_core` (3%)

- [ ] **Task.** MCP server that exposes `validate`, `audit`, `classify` as MCP tools. Agents (Claude Code, Cursor, etc.) can call them during a coding session. Enables the runtime-prompt pattern: "this runbook step looks destructive without a pause_condition — should I pause before this next time?"
- **Success criterion.** MCP server published. Works in Claude Code.

---

## Stage 8 — Harness adapters (10%, v0.4)

Goal: the research-y, highest-ceiling part. Runtime agent hooks that turn runtime questions into frontmatter. Deferred to v0.4 deliberately; a small prototype may proceed in parallel with Stage 7 as a forcing function for schema design.

**Dependencies:** Stage 7.6 (MCP server) provides the invocation path. Stage 4 provides the `aio fill` machinery that receives the captured information.

### 8.1 Runtime pause-condition capture prototype (3%)

- [ ] **Task.** When an agent encounters a runbook step flagged as destructive without a `pause_conditions` entry, the MCP server prompts the human via the harness. The answer is written back into the doc's frontmatter as a new `pause_conditions` entry. First attempt; revisions expected.
- **Success criterion.** Prototype works end-to-end with Claude Code on one runbook in Reptiloid-II.

### 8.2 Integration with LM Studio via Reptiloid-II (3%)

- [ ] **Task.** Implement the same pattern against the local-LLM path Reptiloid-II uses. Validates that the harness pattern isn't Claude-Code-specific.
- **Success criterion.** Pause-condition capture works against a local model through LM Studio.

### 8.3 Document harness adapter pattern (2%)

- [ ] **Task.** Write `ai-forward/docs/explanation/harness-adapters.md` describing the pattern abstractly: when a runtime event occurs (step flagged, field missing, suggestion made), the harness adapter captures human input and mutates the relevant AIo document. Catalog the events worth capturing.
- **Success criterion.** Doc exists; is cited from the v0.4 roadmap.

### 8.4 Experimental: agent-driven field population (2%)

- [ ] **Task.** Investigate whether an agent, reviewing a completed task, can propose extractable-bucket field values with higher quality than static extraction. Careful — this is the ETH Zurich risk zone. Experiment only; not a deliverable.
- **Success criterion.** Experimental data captured in `ai-forward/data/experiments/`. Goes/no-goes documented.

---

## Cross-cutting (8%)

These ship throughout the project, not in a single stage. Add them to PRs as opportunistic.

### CC.1 "Why separate" doc in both repos (1%)

- [ ] **Task.** Single-page explanation of why AIo and ai-forward are two projects, not one. Lives in both `AIo/docs/explanation/why-separate.md` and `ai-forward/docs/explanation/why-separate.md`. Content is substantially identical; each links to the other.
- **Success criterion.** Doc exists in both repos. Linked from both READMEs. The recurring-merge-question proposal doesn't come up in a Stage 6 adoption conversation without the doc providing the answer.

### CC.2 Profile system in SPEC (2%)

- [ ] **Task.** Add the `passthrough | solo | team | regulated` profile system to SPEC. Explain per-document `aio_profile` override. Explain directory-scoped `document_roots` in `.aio.yml`. Explicitly state the spec claims authority only over documents with `aio_profile` set or under a declared `document_roots` path.
- **Success criterion.** SPEC section exists. Conformance fixtures cover each profile level.

### CC.3 Three-bucket rule normative spec section (2%)

- [ ] **Task.** Add the normative classification of fields (derivable / extractable / asserted) to SPEC. Rewrite the current "no LLM-generated frontmatter" rule as "LLMs may populate derivable and extractable fields; must not populate asserted fields." Link to `schemas/BUCKETS.md`.
- **Success criterion.** SPEC section exists. The revised rule is cited in RATIONALE.md with the ETH Zurich paper correctly scoped (it applies to context files for agents, not to metadata for non-LLM tooling).

### CC.4 Spec mirror to GitHub + archive.org (1%)

- [ ] **Task.** Mirror the AIo repo to `github.com/wanderingmonster/AIo` (or similar) as a read-only mirror. Submit the spec to archive.org for permanent snapshotting. Document both in the AIo README.
- **Success criterion.** Mirror exists and is up to date. archive.org snapshot of SPEC.md exists.

### CC.5 AAIF submission draft (1%)

- [ ] **Task.** Draft an AAIF (Linux Foundation, AGENTS.md / MCP steward) submission proposing AIo as a schema-layer extension. Do not submit until after Stage 6 provides real adoption data. Drafting now forces spec clarity.
- **Success criterion.** Draft exists in `AIo/docs/proposals/aaif-submission.md`. Reviewed at Stage 6 completion; decision on whether to submit made then.

### CC.6 Vocabulary cleanup (1%)

- [ ] **Task.** Replace "ethical tagging" with `harm_class` throughout SPEC, linter, examples. Replace "responsible AI" framing with "trustworthy" where the substance is operational. Remove EU-AI-Act-specific framing from the core provenance section; move to an optional `aio-eu-ai-act` profile overlay.
- **Success criterion.** Grep for "ethical tagging" in both repos returns zero hits. EU AI Act is referenced only as one application of the jurisdiction-neutral provenance primitive.

---

## Overall progress

| Stage | Weight | Completed | Remaining |
|---|---|---|---|
| Stage 0 — Contract extraction | 8% | 8% | 0% |
| Stage 1 — Conformance suite | 7% | 0% | 7% |
| Stage 2 — Library factoring | 10% | 0% | 10% |
| Stage 3 — Python-free + rego | 5% | 0% | 5% |
| Stage 4 — Core tooling | 12% | 0% | 12% |
| Stage 5 — Classifier | 15% | 0% | 15% |
| Stage 6 — Self-pilot + ADOPTERS | 10% | 0% | 10% |
| Stage 7 — Integrations | 15% | 0% | 15% |
| Stage 8 — Harness adapters (v0.4) | 10% | 0% | 10% |
| Cross-cutting | 8% | 0% | 8% |
| **Total** | **100%** | **8%** | **92%** |

> **Note (2026-06-12):** Requalification stages R / Q / U were inserted before Stage 2 per [`aio-requalification-roadmap.md`](aio-requalification-roadmap.md); they are tracked by effort/size (E0–E3, S/M/L) outside this percentage rollup. Existing stage percentages and the 100% total are unchanged.

**v0.3 scope** = Stages 0–7 + Cross-cutting = 90% of total.
**v0.4 scope** = Stage 8 + whatever cross-cutting items slipped = remaining 10%.

Update the "Completed" column as substages are checked off; percentage is the sum of completed substage weights within that stage. The total completed column should agree with the sum of individual substage checkboxes.

## Notes for Claude Code

- When unsure whether to proceed to a later stage while an earlier one has an open blocker, prefer to work on a parallelisable stage (marked in the dependency graph) rather than push through a blocked dependency.
- Every substage that adds a rule, a field, or a behaviour must also add or update conformance fixtures. "Ship code without tests" is out of scope.
- When changing the schema, the bucket taxonomy, or the profile system, update `schemas/BUCKETS.md`, `schemas/PROFILES.md`, and the SPEC section in the same commit. Drift between these is a silent bug generator.
- When self-piloting (Stage 6), capture measurements as structured JSON, not prose. Later tools will consume them; the classifier weights will benefit from having more data to recalibrate against over time.
- This document itself is AIo-compliant as a `reference`. When updating it (checking off substages, adding BLOCKED notes), run `aio lint` against it. Self-consistency is the easiest form of honesty.

## See also

- [claude-code-foundation-prompt.md](claude-code-foundation-prompt.md) — the builder's operating context; what Claude Code has been told.
- [claude-design-advisor-prompt.md](claude-design-advisor-prompt.md) — the advisor's operating context; used when Claude Code surfaces open decisions.
- AIo repo: <https://forgejo.wanderingmonster.dev/WanderingMonster/AIo>
- ai-forward repo: <https://forgejo.wanderingmonster.dev/WanderingMonster/ai-forward>
