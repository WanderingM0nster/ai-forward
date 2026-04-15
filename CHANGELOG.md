# Changelog

## 0.1.0-wip

In-progress. Initial draft of the AI-Forward starter kit. Final
version number and release date will be stamped at publication.

### Added

- `.ai-forward/` — the directory adopters copy. Contains:
  - `README.md` — post-adoption guide.
  - `constitution.md` — adopter-editable constitution template, three
    pre-filled articles (harness over agent, additive evolution,
    agent conduct) plus two slots for project-specific commitments.
  - `AGENTS.md` — minimal entry file for coding agents. Three
    subsections, each individually deletable. Honours the ETH /
    Gloaguen finding (arXiv:2602.11988): no directory or spec
    restatement.
  - `PRINCIPLES.md` — verbatim vendored copy of the AI-Forward
    Coding Principles manifesto.
  - `docs/runbooks/_template.md` — AIo v0.2.0-wip runbook template
    with worked example exercising three trust classes (`[A]`, `[B]`,
    `[A][C]`), `pattern: plan-then-execute`, and a pause condition
    tied to a trust-boundary step.
  - `docs/howto/_template.md`, `docs/reference/_template.md`,
    `docs/explanation/_template.md` — minimal templates per AIo
    document type.
  - `tools/aio-lint.py` — AIo reference linter, vendored byte-identical
    from the upstream AIo repository at commit
    `d837de25a60467709cd7286a7ce99ad2300163a5`.
- Repository-root documentation: `README.md`, `ADOPT.md` (brownfield
  walkthrough), `GREENFIELD.md` (greenfield variant), `constitution.md`
  (kit-own governance), `LICENSE` (CC BY-SA 4.0 with attribution to
  AIo and the manifesto).
- Kit's own dogfooded `docs/`: `howto/adopt-ai-forward.md`,
  `explanation/why-a-kit.md`, `reference/what-is-in-the-kit.md`.

### Decisions

- **Spec template dropped.** AIo has no `type: spec`; adopters use
  `howto`, `reference`, or `explanation` as appropriate. An
  explanation template ships in place of the would-have-been spec
  template at `.ai-forward/docs/explanation/_template.md`.
- **No lint config file.** The vendored linter reads no config; only
  CLI flags. Recommended linter promotions (e.g. `--strict` in CI for
  EU-deployed projects, to promote `PR1` to error) are documented as
  prose in `.ai-forward/README.md` rather than as a placeholder file.
- **Kit-own constitution at repo root.** Beyond the foundation
  prompt's minimum, added to clear `CB1` warnings on `ADOPT.md` /
  `GREENFIELD.md` and the dogfooded `docs/`, and to fully exercise
  AIo's `constitutional_basis:` references.
- **Two adoption walkthroughs.** `ADOPT.md` at the root is
  human-readable; `docs/howto/adopt-ai-forward.md` is the agent-terse
  checklist. Different audiences, same procedure.
