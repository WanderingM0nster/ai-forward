#!/usr/bin/env python3
# Vendored from AIo @ d837de25a60467709cd7286a7ce99ad2300163a5 (2026-04-14). Re-vendor from https://forgejo.wanderingmonster.dev/WanderingMonster/AIo — do not edit in place.
"""
aio-lint — reference linter for AIo v0.2.0-wip.

Validates every conformance rule enumerated in SPEC.md §Conformance rules.
Single file, stdlib + pyyaml. Spec is the source of truth; this is one
implementation of the rules. Any implementation checking the same rules
is equally valid.

Per constitution Article 3, v0.2 rule codes (F11, F12, F13, T6, T7, S1, S2,
PR1, PR2, PR3, CB1) apply only to documents declaring `aio_version`
`"0.2.0-wip"` or later. v0.1 documents continue to validate under the v0.1
rule set.

Usage:
    aio-lint.py [--format text|json|github] [--strict] PATH [PATH ...]

Exit codes:
    0  no findings
    1  warnings only
    2  one or more errors (or warnings if --strict)
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable

try:
    import yaml
except ImportError:
    sys.stderr.write("aio-lint requires pyyaml. Install with: pip install pyyaml\n")
    sys.exit(2)

SPEC_VERSION = "0.2.0-wip"

VALID_TYPES = {
    "tutorial", "howto", "reference", "explanation",
    "runbook", "constitution", "inbox",
}
VALID_STATUS_COMMON = {"draft", "exploring", "proposed", "decided", "deprecated"}
VALID_STATUS_CONSTITUTION = VALID_STATUS_COMMON | {"ratified", "amended", "superseded"}
VALID_AUDIENCE = {"human", "ai", "both"}
VALID_PRIORITY = {"critical", "high", "normal", "low"}
VALID_PATTERNS = {
    "action-selector", "plan-then-execute", "map-reduce",
    "dual-llm", "camel", "context-minimization", "none",
}

REQUIRED_FIELDS = [
    "title", "description", "type", "status",
    "audience", "tags", "related", "aio_version",
]

RUNBOOK_ONLY_FIELDS = {
    "pause_conditions", "read_only", "destructive",
    "idempotent", "non_deterministic", "allowed_tools", "pattern",
}

CONSTITUTION_ONLY_FIELDS = {
    "version", "ratified_at", "amendments", "authored_by", "reviewed_by",
}

RUNBOOK_REQUIRED_SECTIONS = [
    "## Pre-conditions",
    "## Steps",
    "## Validation",
    "## Rollback",
    "## Failure modes",
]

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(-[a-z0-9]+)*$")
FENCED_CODE_RE = re.compile(r"^```.*?^```", re.DOTALL | re.MULTILINE)
# Trust-class tag: [A], [B], [C], or any combination. May be backtick-wrapped.
TRUST_CLASS_RE = re.compile(r"`?\[([ABC]+(?:\]\[[ABC]+)*)\]`?")
# RFC 2119 keywords in uppercase.
RFC2119_RE = re.compile(r"\b(MUST|MUST NOT|SHALL|SHALL NOT|SHOULD|SHOULD NOT|MAY)\b")


@dataclass
class Finding:
    path: str
    severity: str  # "error" | "warning"
    code: str      # e.g. "F3"
    message: str
    line: int = 1

    def format_text(self) -> str:
        return f"{self.path}:{self.line}: {self.severity} [{self.code}] {self.message}"

    def format_github(self) -> str:
        level = "error" if self.severity == "error" else "warning"
        return f"::{level} file={self.path},line={self.line}::[{self.code}] {self.message}"


def is_inside_skill_bundle(path: Path) -> bool:
    """A file is inside a skill bundle if any strict ancestor directory
    (above its own parent) contains a SKILL.md. Skill bundles are
    self-contained copies that follow the Agent Skills layout, not AIo's,
    and their internal references/ + scripts/ should be opaque to the linter."""
    for ancestor in path.parents:
        if ancestor == path.parent:
            continue
        if (ancestor / "SKILL.md").exists():
            return True
    return False


def iter_markdown_files(paths: list[str]) -> Iterable[Path]:
    for p in paths:
        path = Path(p)
        if path.is_file() and path.suffix == ".md":
            yield path
        elif path.is_dir():
            for f in path.rglob("*.md"):
                if is_inside_skill_bundle(f):
                    continue
                yield f


def parse_frontmatter(text: str) -> tuple[dict | None, str, str | None]:
    """Return (parsed_dict, body_text, error_message)."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None, text, "no YAML frontmatter block found"
    try:
        data = yaml.safe_load(match.group(1))
    except yaml.YAMLError as exc:
        return None, text[match.end():], f"frontmatter is not valid YAML: {exc}"
    if not isinstance(data, dict):
        return None, text[match.end():], "frontmatter did not parse to a mapping"
    return data, text[match.end():], None


def version_at_least(version_str: str, target_major: int, target_minor: int) -> bool:
    """True if version_str denotes AIo >= target_major.target_minor (ignoring pre-release markers)."""
    if not isinstance(version_str, str):
        return False
    core = version_str.split("-")[0]
    parts = core.split(".")
    try:
        major, minor = int(parts[0]), int(parts[1])
    except (IndexError, ValueError):
        return False
    return (major, minor) >= (target_major, target_minor)


def find_constitution_articles(start: Path) -> set[str] | None:
    """Walk up from `start` looking for a constitution.md. Return the set of
    article ids found (e.g. {'article-1', 'article-2'}), or None if no
    constitution is located."""
    for ancestor in [start.parent] + list(start.parents):
        candidate = ancestor / "constitution.md"
        if candidate.exists():
            try:
                text = candidate.read_text(encoding="utf-8")
            except OSError:
                return None
            ids = set()
            for match in re.finditer(r"^##\s+Article\s+(\d+)", text, re.MULTILINE):
                ids.add(f"article-{match.group(1)}")
            return ids
    return None


def check_frontmatter(fm: dict, path: Path) -> list[Finding]:
    findings: list[Finding] = []
    is_v02 = version_at_least(fm.get("aio_version", ""), 0, 2)
    doctype = fm.get("type")

    def err(code: str, msg: str) -> None:
        findings.append(Finding(str(path), "error", code, msg))

    def warn(code: str, msg: str) -> None:
        findings.append(Finding(str(path), "warning", code, msg))

    # F3 — required fields
    for field in REQUIRED_FIELDS:
        if field not in fm:
            err("F3", f"required field missing: {field}")

    # F4 — type enum
    if (t := fm.get("type")) is not None and t not in VALID_TYPES:
        err("F4", f"type '{t}' not one of {sorted(VALID_TYPES)}")

    # F5 — status enum (constitution has extended statuses)
    if (s := fm.get("status")) is not None:
        allowed = VALID_STATUS_CONSTITUTION if doctype == "constitution" else VALID_STATUS_COMMON
        if s not in allowed:
            err("F5", f"status '{s}' not one of {sorted(allowed)}")

    # F6 — audience enum
    if (a := fm.get("audience")) is not None and a not in VALID_AUDIENCE:
        err("F6", f"audience '{a}' not one of {sorted(VALID_AUDIENCE)}")

    # F7 — aio_version format (pre-release markers permitted in v0.2)
    if (v := fm.get("aio_version")) is not None:
        if not isinstance(v, str) or not VERSION_RE.match(v):
            err("F7", f"aio_version '{v}' must match N.N.N(-tag)*")
        elif v != SPEC_VERSION and not (v == "0.1.0" and is_v02 is False):
            warn("F7", f"aio_version '{v}' does not match linter version {SPEC_VERSION}")

    # F8 — description length
    if (d := fm.get("description")) is not None:
        if not isinstance(d, str):
            err("F8", "description must be a string")
        elif len(d) > 400:
            err("F8", f"description exceeds hard max 400 chars ({len(d)})")
        elif len(d) > 200:
            warn("F8", f"description exceeds recommended 200 chars ({len(d)})")

    # F9 — deprecated/superseded must have superseded_by
    if fm.get("status") in ("deprecated", "superseded") and not fm.get("superseded_by"):
        err("F9", f"status={fm.get('status')} requires superseded_by")

    # F12 — pattern enum (v0.2, error; applies regardless of aio_version if field present)
    if (p := fm.get("pattern")) is not None:
        if p not in VALID_PATTERNS:
            err("F12", f"pattern '{p}' not one of {sorted(VALID_PATTERNS)}")

    # F13 — constitution requires version always; ratified_at only when
    # status is ratified/amended (v0.2). A draft constitution has no
    # ratification date by definition.
    if is_v02 and doctype == "constitution":
        if "version" not in fm:
            err("F13", "constitution requires field: version")
        if fm.get("status") in ("ratified", "amended") and "ratified_at" not in fm:
            err("F13", "constitution with status=ratified|amended requires field: ratified_at")

    # Priority enum
    if (pr := fm.get("priority")) is not None and pr not in VALID_PRIORITY:
        err("F-priority", f"priority '{pr}' not one of {sorted(VALID_PRIORITY)}")

    # T1 — runbook-only fields
    if doctype != "runbook":
        for field in RUNBOOK_ONLY_FIELDS & fm.keys():
            err("T1", f"{field} is only valid on runbook documents")

    # T3 — runbook must declare read_only or destructive
    if doctype == "runbook":
        if not any(fm.get(k) is not None for k in ("read_only", "destructive")):
            warn("T3", "runbook should declare at least one of read_only / destructive")

    # T6 — constitution-only fields (v0.2). All five structured fields are
    # constitution-only; other types use ai_authored/human_reviewed.
    if is_v02 and doctype != "constitution":
        for field in CONSTITUTION_ONLY_FIELDS & fm.keys():
            err("T6", f"{field} is only valid on constitution documents")

    # B4 — retrieval_hooks are questions
    hooks = fm.get("retrieval_hooks") or []
    if not isinstance(hooks, list):
        err("B4", "retrieval_hooks must be a list")
    else:
        for h in hooks:
            if not isinstance(h, str) or not h.rstrip().endswith("?"):
                warn("B4", f"retrieval_hook should end with '?': {h!r}")

    # P1 — ai_authored implies human_reviewed
    if fm.get("ai_authored") is True and not fm.get("human_reviewed"):
        warn("P1", "ai_authored=true without human_reviewed date")

    # P2 — last_verified parses as ISO date, not in future
    if (lv := fm.get("last_verified")) is not None:
        lv_str = lv.isoformat() if isinstance(lv, dt.date) else str(lv)
        if not ISO_DATE_RE.match(lv_str):
            err("P2", f"last_verified '{lv_str}' must be YYYY-MM-DD")
        else:
            try:
                lv_date = dt.date.fromisoformat(lv_str)
                today = dt.date.today()
                if lv_date > today:
                    err("P2", f"last_verified '{lv_str}' is in the future")
                elif (today - lv_date).days > 180 and fm.get("applies_to"):
                    warn("P3", f"last_verified '{lv_str}' is >180 days old on a versioned doc")
            except ValueError:
                err("P2", f"last_verified '{lv_str}' is not a valid date")

    # PC1 / PC2 — pause_conditions structure
    pcs = fm.get("pause_conditions")
    if pcs is not None:
        if not isinstance(pcs, list):
            err("PC1", "pause_conditions must be a list")
        else:
            for i, pc in enumerate(pcs):
                if not isinstance(pc, dict):
                    err("PC1", f"pause_conditions[{i}] must be a mapping")
                    continue
                for key in ("step", "reason", "handoff_to"):
                    if key not in pc:
                        err("PC1", f"pause_conditions[{i}] missing '{key}'")

    # PR1 / PR2 / PR3 — provenance block (v0.2)
    if is_v02:
        prov = fm.get("provenance")
        if prov is not None:
            if not isinstance(prov, dict):
                err("PR2", "provenance must be a mapping")
            else:
                for i, att in enumerate(prov.get("attestations") or []):
                    if not isinstance(att, dict):
                        err("PR3", f"provenance.attestations[{i}] must be a mapping")
                        continue
                    for key in ("predicate_type", "uri", "sha256"):
                        if key not in att:
                            err("PR3", f"provenance.attestations[{i}] missing '{key}'")
                for i, sig in enumerate(prov.get("signatures") or []):
                    if not isinstance(sig, dict):
                        err("PR3", f"provenance.signatures[{i}] must be a mapping")
                        continue
                    for key in ("signer", "method", "signed_at"):
                        if key not in sig:
                            err("PR3", f"provenance.signatures[{i}] missing '{key}'")
        # PR1 — editorial_responsibility expected when human_reviewed set
        audience = fm.get("audience", "both")
        if fm.get("human_reviewed") and audience in ("human", "both"):
            er = (prov or {}).get("editorial_responsibility") if isinstance(prov, dict) else None
            if not er:
                warn("PR1", "human_reviewed set without provenance.editorial_responsibility "
                            "(EU AI Act Article 50(4) expects editorial responsibility)")

    # CB1 — constitutional_basis references (v0.2)
    if is_v02 and (cb := fm.get("constitutional_basis")):
        if not isinstance(cb, list):
            err("CB1", "constitutional_basis must be a list")
        else:
            articles = find_constitution_articles(path)
            if articles is None:
                warn("CB1", "constitutional_basis set but no constitution.md found at project root")
            else:
                for entry in cb:
                    if entry not in articles:
                        warn("CB1", f"constitutional_basis references unknown article '{entry}'")

    return findings


def check_body(fm: dict, body: str, path: Path) -> list[Finding]:
    findings: list[Finding] = []
    is_v02 = version_at_least(fm.get("aio_version", ""), 0, 2)
    doctype = fm.get("type")

    body_no_code = FENCED_CODE_RE.sub("", body)
    headings = re.findall(r"^(#{1,6})\s+(.+?)\s*$", body_no_code, re.MULTILINE)
    h2s = [text.strip() for level, text in headings if level == "##"]

    def err(code: str, msg: str) -> None:
        findings.append(Finding(str(path), "error", code, msg))

    def warn(code: str, msg: str) -> None:
        findings.append(Finding(str(path), "warning", code, msg))

    # T2 — runbook body structure
    if doctype == "runbook":
        expected = [s[3:] for s in RUNBOOK_REQUIRED_SECTIONS]
        present_in_order = [h for h in h2s if h in expected]
        if present_in_order != expected:
            err("T2", f"runbook must have H2 sections in order: {expected}; found {h2s}")

    # T4 — reference and constitution must not have Open questions
    if doctype in ("reference", "constitution") and "Open questions" in h2s:
        err("T4", f"{doctype} documents must not contain '## Open questions'")

    # T7 — constitution body must contain an RFC 2119 keyword (v0.2)
    if is_v02 and doctype == "constitution" and fm.get("status") in ("ratified", "amended"):
        if not RFC2119_RE.search(body):
            err("T7", "constitution body must contain at least one RFC 2119 keyword "
                     "(MUST, MUST NOT, SHOULD, SHOULD NOT, MAY)")

    # B1 — related → ## See also
    if fm.get("related") and "See also" not in h2s:
        err("B1", "non-empty related: requires a '## See also' body section")

    # B2 — not_for → ## Not this document
    if fm.get("not_for") and "Not this document" not in h2s:
        err("B2", "non-empty not_for: requires a '## Not this document' body section")

    # B3 — local related paths resolve
    for ref in (fm.get("related") or []):
        if not isinstance(ref, str) or ref.startswith(("http://", "https://")):
            continue
        resolved = (path.parent / ref).resolve()
        if not resolved.exists():
            warn("B3", f"related path does not resolve: {ref}")

    # PC2 — pause_conditions step references exist
    step_re = re.compile(r"^###?\s*Step\s+(\d+)", re.MULTILINE)
    step_nums = {int(m) for m in step_re.findall(body)}
    # Also accept numbered-list steps inside ## Steps.
    list_step_re = re.compile(r"^(\d+)\.\s+", re.MULTILINE)
    steps_section = extract_section(body, "Steps")
    if steps_section:
        step_nums |= {int(m) for m in list_step_re.findall(steps_section)}
    for pc in (fm.get("pause_conditions") or []):
        if not isinstance(pc, dict):
            continue
        step = pc.get("step")
        if step in ("pre", "post"):
            continue
        if isinstance(step, int) and step not in step_nums:
            warn("PC2", f"pause_conditions.step={step} not found in body")

    # S1 / S2 / F11 — trust-class step checks (v0.2, runbooks only)
    if is_v02 and doctype == "runbook":
        trust_tags_per_step = parse_step_trust_classes(body)
        pattern = fm.get("pattern")

        any_tags = any(tags for tags in trust_tags_per_step.values())
        trifecta_steps = [s for s, tags in trust_tags_per_step.items() if tags == {"A", "B", "C"}]

        # S1 — trifecta step requires dual-llm or camel
        for s in trifecta_steps:
            if pattern not in ("dual-llm", "camel"):
                err("S1", f"step {s} carries trifecta tag [A][B][C]; "
                          f"pattern must be 'dual-llm' or 'camel' (got {pattern!r})")

        # F11 — tagged steps but no pattern
        if any_tags and pattern is None:
            warn("F11", "runbook has trust-class-tagged steps but no pattern: field")

        # S2 — agent audience + no tags at all
        if fm.get("audience") == "ai" and not any_tags:
            warn("S2", "audience: ai runbook has no trust-class tags on any step "
                      "(either trivial or tags forgotten)")

    return findings


def extract_section(body: str, section_name: str) -> str | None:
    """Return the raw text of an ## H2 section, or None if not found."""
    pattern = re.compile(
        rf"^##\s+{re.escape(section_name)}\s*\n(.*?)(?=^##\s+|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(body)
    return match.group(1) if match else None


def parse_step_trust_classes(body: str) -> dict[int, set[str]]:
    r"""Parse the ## Steps section and return {step_number: {trust_classes}}.
    Supports two layouts:
      1. `### Step N — ...` headings followed by prose that may contain tags.
      2. Numbered list items: `N. [A] Description` or `N. \`[A][C]\` Description`.
    """
    steps_section = extract_section(body, "Steps")
    if not steps_section:
        return {}

    out: dict[int, set[str]] = {}

    # Heading-style steps: collect each step's text until next ### or ##.
    heading_re = re.compile(
        r"^###\s+Step\s+(\d+)(.*?)(?=^###\s+Step\s+\d+|^##\s+|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    for match in heading_re.finditer(steps_section):
        step_num = int(match.group(1))
        step_text = match.group(2)
        out[step_num] = extract_trust_classes(step_text)

    # Numbered-list-style steps.
    list_re = re.compile(r"^(\d+)\.\s+(.*?)(?=^\d+\.\s+|^##\s+|^###\s+|\Z)",
                         re.MULTILINE | re.DOTALL)
    for match in list_re.finditer(steps_section):
        step_num = int(match.group(1))
        if step_num in out:
            continue  # heading-style already recorded
        step_text = match.group(2)
        out[step_num] = extract_trust_classes(step_text)

    return out


def extract_trust_classes(text: str) -> set[str]:
    """Given a step's text, return the union of trust classes tagged in it.
    Only considers the first non-whitespace token-ish region to avoid picking
    up '[A]' in prose further down."""
    # Look at up to the first 400 chars of the step.
    head = text[:400]
    result: set[str] = set()
    for match in TRUST_CLASS_RE.findall(head):
        for ch in match:
            if ch in ("A", "B", "C"):
                result.add(ch)
    return result


def check_file(path: Path, strict_scope: bool = False) -> list[Finding]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return [Finding(str(path), "error", "IO", f"cannot read: {exc}")]

    # AIo only governs files that declare themselves AIo documents. Files
    # without frontmatter (CHANGELOG.md, LICENSE, plain SKILL.md) follow other
    # ecosystem conventions and are skipped unless --strict-scope.
    if not text.startswith("---"):
        if strict_scope:
            return [Finding(str(path), "error", "F1",
                            "file does not begin with '---' frontmatter")]
        return []
    fm, body, parse_err = parse_frontmatter(text)
    if parse_err:
        return [Finding(str(path), "error", "F2", parse_err)]
    # A document with frontmatter but no aio_version is not claiming AIo
    # conformance — likely a SKILL.md or other ecosystem manifest.
    if "aio_version" not in fm and not strict_scope:
        return []

    # F10 — inbox staleness (uses mtime as proxy for git last-modified)
    findings: list[Finding] = []
    if fm.get("type") == "inbox":
        age_days = (dt.datetime.now() - dt.datetime.fromtimestamp(path.stat().st_mtime)).days
        if age_days > 90:
            findings.append(Finding(str(path), "warning", "F10",
                                    f"inbox document is {age_days} days old — promote, archive, or delete"))

    findings.extend(check_frontmatter(fm, path))
    findings.extend(check_body(fm, body, path))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=f"AIo reference linter v{SPEC_VERSION}")
    parser.add_argument("paths", nargs="+", help="Files or directories to lint")
    parser.add_argument("--format", choices=("text", "json", "github"), default="text")
    parser.add_argument("--strict", action="store_true",
                        help="Treat warnings as errors in exit code")
    parser.add_argument("--strict-scope", action="store_true",
                        help="Lint every .md file, not only files declaring aio_version")
    parser.add_argument("--version", action="version", version=f"aio-lint {SPEC_VERSION}")
    args = parser.parse_args()

    all_findings: list[Finding] = []
    file_count = 0
    for path in iter_markdown_files(args.paths):
        file_count += 1
        all_findings.extend(check_file(path, strict_scope=args.strict_scope))

    errors = [f for f in all_findings if f.severity == "error"]
    warnings = [f for f in all_findings if f.severity == "warning"]

    if args.format == "json":
        sys.stdout.write(json.dumps({
            "spec_version": SPEC_VERSION,
            "files_checked": file_count,
            "findings": [asdict(f) for f in all_findings],
            "errors": len(errors),
            "warnings": len(warnings),
        }, indent=2) + "\n")
    elif args.format == "github":
        for f in all_findings:
            sys.stdout.write(f.format_github() + "\n")
    else:
        for f in all_findings:
            sys.stdout.write(f.format_text() + "\n")
        sys.stdout.write(
            f"\n{file_count} file(s) checked. {len(errors)} error(s), {len(warnings)} warning(s).\n"
        )

    if errors:
        return 2
    if warnings and args.strict:
        return 2
    if warnings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
