<!-- Vendored verbatim from the AI-Forward Coding Principles manifesto (v2). Re-vendor wholesale; do not edit in place. -->

# AI-Forward Coding Principles (v2)

> The AI-forward coding discipline is the discipline of engineering the **harness**
> — the typed, scoped, provenance-tagged surfaces on which agents operate.
> Agents are commodities; harnesses are not. Code, docs, runbooks, IPC
> messages, commits, and traces are all part of the harness. If a surface is
> untyped, unscoped, or unattributed, it is a liability, regardless of whether
> a human or an agent touches it.

Five pillars. Each is prescriptive. Each cites what it rests on.

---

## Pillar 1 — Architecture for Context Economy

The unit of cost is no longer the line of code. It is the token in the agent's
context window, and secondarily the tool-call round-trip. Architecture
decisions are context-economy decisions.

**Principles.**

- **Optimise for local reasoning, not file length.** The old "300-line file"
  heuristic was a proxy for "how much context does a change require?" Restate
  it directly: *a change should be completable with the file under edit plus
  at most two referenced files loaded into context.* If three or more files
  must be co-resident to reason about a change, the boundary is wrong.
  Symptoms: shared mutable state across modules, implicit ordering contracts,
  type definitions that live far from their use sites.
- **Hexagonal architecture, unchanged.** Ports and adapters remain the
  cleanest way to keep domain logic context-portable. The domain should be
  readable without loading any adapter. This is now a context-economy claim,
  not an aesthetic one.
- **Semantic names over short names.** `parseInvoiceLineItemFromLegacyXml` beats
  `parseInv` because the agent's retrieval is lexical before it is semantic.
  Names are the cheapest retrieval hook you have.
- **`Result<T, E>` at every boundary.** Exceptions erase the control-flow graph
  the agent needs to reason locally. Typed errors preserve it. In Rust this is
  native; in TypeScript use a discriminated union (`neverthrow`, or roll your
  own — the library matters less than the discipline).
- **Reactive primitives that localise state.** Svelte 5 runes (`$state`,
  `$derived`, `$effect`) replace the "where does this value come from?"
  archaeology that store-based code demanded. Use them. Co-locate state with
  the component that owns it; lift only when two components genuinely share.
- **Context files are not free.** The ETH Zurich finding (Gloaguen et al.,
  arXiv:2602.11988) is not a curiosity. LLM-generated context files reduced
  task success by ~3% and raised cost by 20%+. Human-written files improved
  success by only ~4%. **Rule: a context file earns its place by containing
  information the agent cannot infer from the code itself.** Coding style,
  test framework, build commands — fine. Restatements of what `package.json`
  already says — delete. An `AGENTS.md` that paraphrases the directory
  structure is a tax, not an asset.

**What this replaces.** The v1 "micro-modularity" framing was directionally
right but metric-less. The new framing gives you a test: load the file in
your head (or in an agent's context); can you finish the change? If no, split.

---

## Pillar 2 — Spec-Driven Development

Prompt-Driven Development was a local name for what the industry now calls
Spec-Driven Development (SDD). Adopt the industry name and the industry's
tooling.

**Principles.**

- **The spec is the primary artifact.** Code is a derivation. This is Tessl's
  position and the direction Spec Kit, OpenSpec, and Kiro all point in.
  Practically: a change starts with a spec document, not a branch.
- **Use Spec Kit for greenfield scaffolds.** It is the de facto open standard,
  Apache 2.0, and converged on by enough of the ecosystem to be a safe bet.
  Its `/specify`, `/plan`, `/tasks` command structure is worth adopting even
  if you diverge on implementation.
- **Use OpenSpec for brownfield deltas.** Spec Kit assumes you are starting
  from nothing. You rarely are. OpenSpec's delta markers (`ADDED`, `MODIFIED`,
  `REMOVED`, `RENAMED`) give you a reviewable diff against existing behaviour,
  which is what most real changes are.
- **EARS for requirements sentences.** "When `<trigger>`, the `<system>` shall
  `<response>`" is boring and exact. Kiro's adoption of it validates what
  aerospace has known for twenty years. Use it in acceptance criteria.
- **Mermaid scaffolds, reviewed before code.** A sequence or state diagram in
  the spec is cheaper to fix than a PR. The review step is the point: if the
  diagram is wrong, the code will be wrong.
- **A `[FEATURE]_SPEC.md` per non-trivial change, in AIo format.** Type it
  (`type: spec`, `status: draft|approved|implemented`), give it a
  `retrieval_hooks:` list, link the diagram, link the tests that will verify
  it. The spec is a document in the system, not a Notion page.

**What this replaces.** v1's "Prompt-Driven Development" name was parochial and
undersold the discipline. SDD is the name of the field; PDD was us reinventing
it in miniature.

---

## Pillar 3 — Harness Engineering & On-the-Loop Workflow

The human is not in the loop reviewing every diff. The human is *on the loop*
designing the harness that makes the loop safe. This is Böckeler's framing
synthesising OpenAI's "harness engineering" term, and it is the correct one.

**The three-layer harness.**

1. **Context layer.** What the agent can see. Governed by the four context
   engineering moves (Anthropic/LangChain): *write* (persist state outside
   the window), *select* (just-in-time retrieval), *compress* (compaction,
   tool-result clearing — the ~59% waste figure is real), *isolate*
   (subagents with scoped contexts).
2. **Constraint layer.** What the agent can do. Tool allow-lists, typed IPC
   boundaries, capability checks, the Rule of Two (see Pillar 4).
3. **Entropy-fighting layer.** What catches the agent when it drifts. One-
   command determinism: `pnpm typecheck && pnpm test && pnpm lint` must
   reproduce the exact state that passed in CI. Red/green TDD as a leash —
   the agent writes the failing test first, runs it, *sees it fail*, then
   implements. Willison's first rule — "first run the tests" — applies to
   the agent, not just to you.

**Principles.**

- **TDD-AI leashes are red/green TDD, enforced by the harness.** The agent
  may not commit without a passing test suite; the agent may not write
  implementation code before the failing test. This is enforced by hooks,
  not by asking nicely.
- **Atomic commits, conventional messages, agent-authored.** One logical
  change per commit; the commit message describes intent, not mechanics.
  Agents are good at this if you make the constraint explicit.
- **Subagents for context isolation, not for parallelism.** A subagent call
  is a context firewall: the parent agent sees only the subagent's summary,
  not its scratch work. Use subagents when the work would otherwise pollute
  the parent's window. Parallelism is a side benefit.
- **Compaction is not compression; it is curation.** When you compact a
  context, you are deciding what the agent will remember. Treat it as an
  editorial act, not a mechanical one. Keep the spec, the failing test, the
  last passing commit; drop the exploratory tool calls.
- **Measure context waste.** Log input-token counts per task. If they grow
  linearly with task duration, your harness is leaking. Tool-result clearing
  and just-in-time retrieval are the first fixes.

**What this replaces.** v1's Pillar 3 conflated workflow mechanics (commits,
commands) with human positioning ("HITL"). The on-the-loop framing makes the
human role explicit: you design the harness, you do not babysit the agent.

---

## Pillar 4 — Security by Pattern

The Lethal Trifecta (Willison) — private data + untrusted input + external
communication — is an existence proof, not a warning. If your agent has all
three, it is exploitable. Meta's Rule of Two formalises the mitigation: any
agent session may have at most two of the three. Below that, compose from
the six design patterns (Beurer-Kellner et al., arXiv:2506.08837).

**The six patterns, as a decision tree.**

- **Action-Selector.** Agent picks from a fixed menu of pre-approved actions.
  Use when the action space is enumerable and small. Highest integrity, lowest
  utility.
- **Plan-Then-Execute.** Agent produces a full plan; plan is validated (by
  human or by rules); execution is mechanical. Use for multi-step operations
  where the steps are known in advance.
- **LLM Map-Reduce.** Parallel subagents on sharded inputs, results aggregated
  by an untrusted-input-free reducer. Use for bulk document processing.
- **Dual LLM.** Privileged LLM (sees private data, emits actions) never sees
  untrusted input; quarantined LLM (sees untrusted input) never emits actions.
  Use when you must process untrusted input but hold private data.
- **Code-Then-Execute (CaMeL).** Agent emits code in a restricted language;
  code is executed in a sandbox with capability checks. Tauri IPC is a natural
  fit here: the agent emits an IPC message, the Rust side validates against a
  capability schema, then executes.
- **Context-Minimization.** Strip the context to the minimum needed for the
  current step. Composable with everything above.

**Principles.**

- **Classify every agent session by trifecta membership.** Before the session
  starts, enumerate: does it see private data? Does it ingest untrusted input?
  Can it communicate externally? If the answer is three yeses, redesign.
- **Tauri IPC is your CaMeL boundary.** Every `invoke` command is a
  capability. Type the payload with Zod on the TypeScript side and `serde`
  with validation on the Rust side. Reject unknown fields. Log the full
  command with provenance (which agent session, which spec, which commit).
- **YAML/Zod validation at every trust boundary.** Runbooks, config files,
  tool inputs, tool outputs. The agent is allowed to be wrong; the schema is
  not allowed to let the wrong thing through.
- **Architectural review commits.** Any change that moves a trust boundary
  (new IPC command, new external tool, new data source) gets a human-reviewed
  commit regardless of how small the code change is. The commit message cites
  which pattern the new boundary implements.

**What this replaces.** v1's Pillar 4 was a checklist. This is a decision
framework. You pick a pattern, you cite it, you implement it.

---

## Pillar 5 — Typed Documentation & Trace Hygiene

Documentation is part of the system. It is retrieved, parsed, and acted on
by agents. It must be typed for the same reasons code must be typed.

**Principles.**

- **Five document types, no others.** Tutorial, how-to, reference, explanation
  (Diataxis), plus **runbook** (AI-executable procedure). Every document
  declares its type in frontmatter. Mixed-type documents are refactored.
- **MCP-aligned execution hints on runbooks.** `read_only`, `destructive`,
  `idempotent`, `non_deterministic`. These are not decorative; they drive
  harness decisions (whether to dry-run, whether to require confirmation,
  whether to allow parallel execution).
- **`retrieval_hooks:` are first-class.** The agent finds documents via
  lexical match. Name the hooks you want matched. This is the cheapest
  precision-and-recall lever you have.
- **`not_for:` and `pause_conditions:` are safety properties.** A runbook
  that says "not for: production databases" and "pause if: row count > 1M"
  gives the harness veto points. Use them.
- **Provenance fields are mandatory.** `authored_by`, `human_reviewed`,
  `reviewed_by`, `reviewed_at`. The EU AI Act Article 50(4) carve-out for
  human-reviewed content with editorial responsibility maps directly to
  these fields. Populate them.
- **Trace hygiene is documentation.** Every agent session emits a trace.
  The trace references the spec, the runbook, the tool calls, the context
  size at each step, and the final diff. Traces are searchable; traces are
  reviewed; traces are how you find context waste after the fact. See AIo
  v0.2's trace schema.
- **`llms.txt` at the project root points to the document index.** Not to
  the README, not to the landing page. To the index of typed documents.

**What this adds.** v1 had no pillar for documentation. The research — AIo,
Agent Skills, llms.txt convergence, EU AI Act alignment, ETH's finding that
context files are usually net-negative — makes it clear that documentation
quality is now a primary axis of AI-forward practice, not a supporting
concern.

---

## What to do on Monday

1. Pick one repo. Add an `AGENTS.md` that contains only non-inferable
   information. Delete anything that restates `package.json` or the directory
   tree.
2. Convert one existing how-to to AIo format with full frontmatter, including
   `retrieval_hooks`, `not_for`, and `pause_conditions` if it's a runbook.
3. Classify your most-used agent session against the Rule of Two. Write down
   which pattern from the six it implements. If you can't, redesign it.
4. Add input-token logging to your agent harness. Look at one week's data.
   The leaks will be obvious.
5. Write a one-page constitution (see AIo v0.2) with the three or four
   principles you will not violate. Version it. Amend it deliberately.

---

## Sources

- Gloaguen et al., *The Unreasonable Effectiveness of Reasoning in LLM-Generated
  Context Files*, arXiv:2602.11988
- Beurer-Kellner et al., *Design Patterns for Secure LLM Agents*,
  arXiv:2506.08837
- Willison, *The Lethal Trifecta*; *Agentic Engineering Patterns*
- Böckeler, *Exploring Gen AI* (martinfowler.com); Morris, *Humans and Agents
  in Software Engineering Loops*
- Meta AI, *The Agents Rule of Two*
- Anthropic, *Context Engineering for Coding Agents*; *Agent Skills*
  (agentskills.io)
- GitHub Spec Kit; Tessl; OpenSpec; AWS Kiro
- AGENTS.md / AAIF; MCP specification
- EU AI Act Article 50; Code of Practice on Transparency (Dec 2025 draft)
