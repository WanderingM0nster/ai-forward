# ============================================================================
# VENDORED — DO NOT EDIT.
# Source:        AIo tools/aio-lint.py
# Source commit: b21d418ed1a404e356b98e4d6520cb598a6c9e1e
# Vendored:      2026-06-12
# Verbatim copy of the AIo reference linter. Edit the source in AIo and re-run
# the R.6 vendoring procedure; never patch this copy. The schema it validates
# against is vendored alongside at ../schemas/aio-0.2.0.json. CI's drift-guard
# step fails the build if either pinned SHA-256 below stops matching.
# Pins (SHA-256):
#   linter-body: 5d4a84964b42f8ae816ce6346a9c338bda0182e9d4b9743f94dc6dc0ac4237aa
#   schema:      09a760f71e3be5535815b22bbc93d030ef9a9e1b6c835f31a5adf635c2b99ef8
# === END VENDOR HEADER ===
#!/usr/bin/env python3
"""
aio-lint — reference linter for AIo v0.2.0.

Structural frontmatter rules are delegated to `schemas/aio-0.2.0.json`;
`_map_schema_error` translates each jsonschema ValidationError back to its
AIo rule code. Rules the schema cannot express live in `cross_field_rules`
and `check_body`. Docs with `aio_version < 0.2` use `validate_v01_fallback`.
See `schemas/KNOWN-DEVIATIONS.md` for the per-code rationale.

Usage: aio-lint.py [--format text|json|github] [--strict] PATH [...]
Exit: 0 clean, 1 warnings only, 2 errors (or warnings if --strict).
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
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
try:
    import jsonschema
except ImportError:
    sys.stderr.write("aio-lint requires jsonschema. Install with: pip install jsonschema\n")
    sys.exit(2)

SPEC_VERSION = "0.2.0"
SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schemas" / f"aio-{SPEC_VERSION}.json"

REQUIRED_FIELDS = ["title", "description", "type", "status",
                   "audience", "tags", "related", "aio_version"]
VALID_TYPES = {"tutorial", "howto", "reference", "explanation",
               "runbook", "constitution", "inbox"}
VALID_STATUS_V01 = {"draft", "exploring", "proposed", "decided", "deprecated"}
VALID_AUDIENCE = {"human", "ai", "both"}
VALID_PRIORITY = {"critical", "high", "normal", "low"}
RUNBOOK_ONLY_FIELDS = {"pause_conditions", "read_only", "destructive",
                       "idempotent", "non_deterministic", "allowed_tools", "pattern"}
RUNBOOK_REQUIRED_SECTIONS = ["Pre-conditions", "Steps", "Validation",
                             "Rollback", "Failure modes"]

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(-[a-z0-9]+)*$")
FENCED_CODE_RE = re.compile(r"^```.*?^```", re.DOTALL | re.MULTILINE)
TRUST_CLASS_RE = re.compile(r"`?\[([ABC]+(?:\]\[[ABC]+)*)\]`?")
RFC2119_RE = re.compile(r"\b(MUST|MUST NOT|SHALL|SHALL NOT|SHOULD|SHOULD NOT|MAY)\b")


@dataclass
class Finding:
    path: str
    severity: str
    code: str
    message: str
    line: int = 1

    def format_text(self) -> str:
        return f"{self.path}:{self.line}: {self.severity} [{self.code}] {self.message}"

    def format_github(self) -> str:
        lvl = "error" if self.severity == "error" else "warning"
        return f"::{lvl} file={self.path},line={self.line}::[{self.code}] {self.message}"


_SCHEMA_CACHE: dict = {}


def _load_schema():
    # Each allOf entry's $comment starts with its AIo code ('F13:', 'T1:'...),
    # so the mapper survives allOf reordering.
    if not _SCHEMA_CACHE:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        _SCHEMA_CACHE["validator"] = jsonschema.Draft202012Validator(schema)
        _SCHEMA_CACHE["allof_codes"] = {
            i: (e.get("$comment") or "").split(":", 1)[0].strip()
            for i, e in enumerate(schema.get("allOf", []))}
    return _SCHEMA_CACHE["validator"], _SCHEMA_CACHE["allof_codes"]


def _to_json_compatible(obj):
    if isinstance(obj, dict):
        return {k: _to_json_compatible(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_to_json_compatible(v) for v in obj]
    if isinstance(obj, (dt.date, dt.datetime)):
        return obj.isoformat()
    return obj


def _map_schema_error(error, allof_codes: dict[int, str]) -> str:
    v, p, sp = error.validator, list(error.absolute_path), list(error.schema_path)
    field = p[-1] if p else None
    ac = next((allof_codes.get(sp[i + 1], "")
               for i in range(len(sp) - 1)
               if sp[i] == "allOf" and isinstance(sp[i + 1], int)), "")
    if v == "enum":
        return {"type": "F4", "status": "F5", "audience": "F6",
                "pattern": "F12", "priority": "F-priority"}.get(field, "F-schema")
    if v == "pattern" and field == "aio_version": return "F7"
    if v == "maxLength" and field == "description": return "F8"
    if v == "required":
        if p and p[0] == "pause_conditions": return "PC1"
        if len(p) >= 2 and p[0] == "provenance" and p[1] in ("attestations", "signatures"): return "PR3"
        return ac if ac in ("F9", "F13") else "F3"
    if v == "type":
        if p == ["provenance"]: return "PR2"
        if p and p[0] == "retrieval_hooks": return "B4"
        if p == ["pause_conditions"]: return "PC1"
        if p == ["constitutional_basis"]: return "CB1"
    if "does not allow" in error.message and ac in ("T1", "T6"): return ac
    return "F-schema"


def validate_with_schema(fm: dict, path: Path) -> list[Finding]:
    validator, allof_codes = _load_schema()
    return [Finding(str(path), "error", _map_schema_error(e, allof_codes), e.message)
            for e in validator.iter_errors(_to_json_compatible(fm))]


def validate_v01_fallback(fm: dict, path: Path) -> list[Finding]:
    out: list[Finding] = []
    def err(c, m): out.append(Finding(str(path), "error", c, m))
    for f in REQUIRED_FIELDS:
        if f not in fm: err("F3", f"required field missing: {f}")
    for code, key, allowed in (("F4", "type", VALID_TYPES),
                               ("F5", "status", VALID_STATUS_V01),
                               ("F6", "audience", VALID_AUDIENCE),
                               ("F-priority", "priority", VALID_PRIORITY)):
        if (val := fm.get(key)) is not None and val not in allowed:
            err(code, f"{key} '{val}' not one of {sorted(allowed)}")
    v = fm.get("aio_version")
    if v is not None and (not isinstance(v, str) or not VERSION_RE.match(v)):
        err("F7", f"aio_version '{v}' must match N.N.N(-tag)*")
    d = fm.get("description")
    if d is not None and not isinstance(d, str): err("F8", "description must be a string")
    elif isinstance(d, str) and len(d) > 400:
        err("F8", f"description exceeds hard max 400 chars ({len(d)})")
    if fm.get("status") in ("deprecated", "superseded") and not fm.get("superseded_by"):
        err("F9", f"status={fm.get('status')} requires superseded_by")
    if fm.get("type") != "runbook":
        for f in RUNBOOK_ONLY_FIELDS & fm.keys():
            err("T1", f"{f} is only valid on runbook documents")
    return out


def cross_field_rules(fm: dict, path: Path) -> list[Finding]:
    """Rules outside JSON Schema's reach: soft warnings sharing codes with
    schema-enforced errors (F7, F8, B4), context-dependent pairs (T3, P1,
    PR1), wall-clock checks (P2, P3), and filesystem walks (CB1)."""
    out: list[Finding] = []
    is_v02 = version_at_least(fm.get("aio_version", ""), 0, 2)
    doctype = fm.get("type")
    def err(c, m): out.append(Finding(str(path), "error", c, m))
    def warn(c, m): out.append(Finding(str(path), "warning", c, m))

    v = fm.get("aio_version")
    if isinstance(v, str) and VERSION_RE.match(v) and v != SPEC_VERSION \
            and not (v == "0.1.0" and not is_v02):
        warn("F7", f"aio_version '{v}' does not match linter version {SPEC_VERSION}")
    d = fm.get("description")
    if isinstance(d, str) and 200 < len(d) <= 400:
        warn("F8", f"description exceeds recommended 200 chars ({len(d)})")
    hooks = fm.get("retrieval_hooks") or []
    for h in hooks if isinstance(hooks, list) else []:
        if isinstance(h, str) and not h.rstrip().endswith("?"):
            warn("B4", f"retrieval_hook should end with '?': {h!r}")
    if doctype == "runbook" and not any(fm.get(k) is not None for k in ("read_only", "destructive")):
        warn("T3", "runbook should declare at least one of read_only / destructive")
    if fm.get("ai_authored") is True and not fm.get("human_reviewed"):
        warn("P1", "ai_authored=true without human_reviewed date")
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
    if is_v02 and fm.get("human_reviewed") and fm.get("audience", "both") in ("human", "both"):
        prov = fm.get("provenance")
        er = prov.get("editorial_responsibility") if isinstance(prov, dict) else None
        if not er:
            warn("PR1", "human_reviewed set without provenance.editorial_responsibility "
                       "(EU AI Act Article 50(4) expects editorial responsibility)")
    if is_v02 and isinstance(cb := fm.get("constitutional_basis"), list) and cb:
        articles = find_constitution_articles(path)
        if articles is None:
            warn("CB1", "constitutional_basis set but no constitution.md found at project root")
        else:
            for entry in cb:
                if entry not in articles:
                    warn("CB1", f"constitutional_basis references unknown article '{entry}'")
    return out


def check_body(fm: dict, body: str, path: Path) -> list[Finding]:
    out: list[Finding] = []
    is_v02 = version_at_least(fm.get("aio_version", ""), 0, 2)
    doctype = fm.get("type")
    body_no_code = FENCED_CODE_RE.sub("", body)
    h2s = [t.strip() for lvl, t in
           re.findall(r"^(#{1,6})\s+(.+?)\s*$", body_no_code, re.MULTILINE) if lvl == "##"]
    def err(c, m): out.append(Finding(str(path), "error", c, m))
    def warn(c, m): out.append(Finding(str(path), "warning", c, m))

    if doctype == "runbook":
        present = [h for h in h2s if h in RUNBOOK_REQUIRED_SECTIONS]
        if present != RUNBOOK_REQUIRED_SECTIONS:
            err("T2", f"runbook must have H2 sections in order: {RUNBOOK_REQUIRED_SECTIONS}; found {h2s}")
    if doctype in ("reference", "constitution") and "Open questions" in h2s:
        err("T4", f"{doctype} documents must not contain '## Open questions'")
    if is_v02 and doctype == "constitution" and fm.get("status") in ("ratified", "amended") \
            and not RFC2119_RE.search(body):
        err("T7", "constitution body must contain at least one RFC 2119 keyword "
                 "(MUST, MUST NOT, SHOULD, SHOULD NOT, MAY)")
    if fm.get("related") and "See also" not in h2s:
        err("B1", "non-empty related: requires a '## See also' body section")
    if fm.get("not_for") and "Not this document" not in h2s:
        err("B2", "non-empty not_for: requires a '## Not this document' body section")
    for ref in (fm.get("related") or []):
        if isinstance(ref, str) and not ref.startswith(("http://", "https://")) \
                and not (path.parent / ref).resolve().exists():
            warn("B3", f"related path does not resolve: {ref}")
    step_nums = {int(m) for m in re.findall(r"^###?\s*Step\s+(\d+)", body, re.MULTILINE)}
    if steps := extract_section(body, "Steps"):
        step_nums |= {int(m) for m in re.findall(r"^(\d+)\.\s+", steps, re.MULTILINE)}
    for pc in (fm.get("pause_conditions") or []):
        if isinstance(pc, dict) and isinstance(pc.get("step"), int) and pc["step"] not in step_nums:
            warn("PC2", f"pause_conditions.step={pc['step']} not found in body")
    if is_v02 and doctype == "runbook":
        trust = parse_step_trust_classes(body)
        pattern = fm.get("pattern")
        any_tags = any(t for t in trust.values())
        for s, tags in trust.items():
            if tags == {"A", "B", "C"} and pattern not in ("dual-llm", "camel"):
                err("S1", f"step {s} carries trifecta tag [A][B][C]; "
                          f"pattern must be 'dual-llm' or 'camel' (got {pattern!r})")
        if any_tags and pattern is None:
            warn("F11", "runbook has trust-class-tagged steps but no pattern: field")
        if fm.get("audience") == "ai" and not any_tags:
            warn("S2", "audience: ai runbook has no trust-class tags on any step "
                      "(either trivial or tags forgotten)")
    return out


def is_inside_skill_bundle(path: Path) -> bool:
    return any(a != path.parent and (a / "SKILL.md").exists() for a in path.parents)


def iter_markdown_files(paths: list[str]) -> Iterable[Path]:
    for p in paths:
        path = Path(p)
        if path.is_file() and path.suffix == ".md":
            yield path
        elif path.is_dir():
            for f in path.rglob("*.md"):
                if not is_inside_skill_bundle(f):
                    yield f


def parse_frontmatter(text: str) -> tuple[dict | None, str, str | None]:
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


def version_at_least(version_str: str, major: int, minor: int) -> bool:
    if not isinstance(version_str, str):
        return False
    parts = version_str.split("-")[0].split(".")
    try:
        return (int(parts[0]), int(parts[1])) >= (major, minor)
    except (IndexError, ValueError):
        return False


def find_constitution_articles(start: Path) -> set[str] | None:
    for ancestor in [start.parent] + list(start.parents):
        candidate = ancestor / "constitution.md"
        if candidate.exists():
            try:
                text = candidate.read_text(encoding="utf-8")
            except OSError:
                return None
            return {f"article-{m.group(1)}"
                    for m in re.finditer(r"^##\s+Article\s+(\d+)", text, re.MULTILINE)}
    return None


def extract_section(body: str, name: str) -> str | None:
    m = re.search(rf"^##\s+{re.escape(name)}\s*\n(.*?)(?=^##\s+|\Z)", body, re.MULTILINE | re.DOTALL)
    return m.group(1) if m else None


def parse_step_trust_classes(body: str) -> dict[int, set[str]]:
    steps = extract_section(body, "Steps")
    if not steps:
        return {}
    out: dict[int, set[str]] = {}
    for m in re.finditer(r"^###\s+Step\s+(\d+)(.*?)(?=^###\s+Step\s+\d+|^##\s+|\Z)",
                         steps, re.MULTILINE | re.DOTALL):
        out[int(m.group(1))] = extract_trust_classes(m.group(2))
    for m in re.finditer(r"^(\d+)\.\s+(.*?)(?=^\d+\.\s+|^##\s+|^###\s+|\Z)",
                         steps, re.MULTILINE | re.DOTALL):
        n = int(m.group(1))
        if n not in out:
            out[n] = extract_trust_classes(m.group(2))
    return out


def extract_trust_classes(text: str) -> set[str]:
    # Truncated to the first 400 chars so `[A]` in trailing prose is ignored.
    return {ch for m in TRUST_CLASS_RE.findall(text[:400]) for ch in m if ch in "ABC"}


def check_frontmatter(fm: dict, path: Path) -> list[Finding]:
    structural = (validate_with_schema(fm, path)
                  if version_at_least(fm.get("aio_version", ""), 0, 2)
                  else validate_v01_fallback(fm, path))
    return structural + cross_field_rules(fm, path)


def is_aio_ignored(path: Path) -> bool:
    """True if the nearest ancestor `.aioignore` exempts this file from the
    not-claimed warnings (F14/F15). Patterns are simple globs (fnmatch),
    one per line, '#' for comments, matched against the file's path relative
    to the `.aioignore` directory; a trailing '/' exempts a whole subtree.
    Nearest `.aioignore` wins."""
    for anc in path.parents:
        ignore = anc / ".aioignore"
        if not ignore.exists():
            continue
        try:
            lines = ignore.read_text(encoding="utf-8").splitlines()
        except OSError:
            return False
        rel = path.relative_to(anc).as_posix()
        for raw in lines:
            pat = raw.strip()
            if not pat or pat.startswith("#"):
                continue
            if pat.endswith("/"):
                if rel == pat[:-1] or rel.startswith(pat):
                    return True
            elif fnmatch.fnmatch(rel, pat):
                return True
        return False  # nearest .aioignore consulted; no match → not exempt
    return False


def check_file(path: Path, strict_scope: bool = False) -> list[Finding]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return [Finding(str(path), "error", "IO", f"cannot read: {exc}")]
    if not text.startswith("---"):
        if is_aio_ignored(path):
            return []
        if strict_scope:
            return [Finding(str(path), "error", "F1",
                            "file does not begin with '---' frontmatter")]
        return [Finding(str(path), "warning", "F14",
                        "no YAML frontmatter; file is not AIo-claimed. Add frontmatter "
                        "to claim it, or exempt it explicitly in .aioignore")]
    fm, body, parse_err = parse_frontmatter(text)
    if parse_err:
        return [Finding(str(path), "error", "F2", parse_err)]
    if "aio_version" not in fm:
        if is_aio_ignored(path):
            return []
        if not strict_scope:
            return [Finding(str(path), "warning", "F15",
                            "frontmatter present but no aio_version; the document is "
                            "silently skipped by validation. Add aio_version to claim it, "
                            "or exempt it explicitly in .aioignore")]
        # strict_scope: fall through to full validation (missing aio_version → F3)
    out: list[Finding] = []
    if fm.get("type") == "inbox" and (age := (
            dt.datetime.now() - dt.datetime.fromtimestamp(path.stat().st_mtime)).days) > 90:
        out.append(Finding(str(path), "warning", "F10",
            f"inbox document is {age} days old — promote, archive, or delete"))
    out.extend(check_frontmatter(fm, path))
    out.extend(check_body(fm, body, path))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=f"AIo reference linter v{SPEC_VERSION}")
    ap.add_argument("paths", nargs="+", help="Files or directories to lint")
    ap.add_argument("--format", choices=("text", "json", "github"), default="text")
    ap.add_argument("--strict", action="store_true", help="Treat warnings as errors in exit code")
    ap.add_argument("--strict-scope", action="store_true",
                    help="Lint every .md file, not only files declaring aio_version")
    ap.add_argument("--version", action="version", version=f"aio-lint {SPEC_VERSION}")
    args = ap.parse_args()

    findings, file_count = [], 0
    for path in iter_markdown_files(args.paths):
        file_count += 1
        findings.extend(check_file(path, strict_scope=args.strict_scope))
    errors = [f for f in findings if f.severity == "error"]
    warnings = [f for f in findings if f.severity == "warning"]

    if args.format == "json":
        sys.stdout.write(json.dumps({"spec_version": SPEC_VERSION, "files_checked": file_count,
            "findings": [asdict(f) for f in findings],
            "errors": len(errors), "warnings": len(warnings)}, indent=2) + "\n")
    elif args.format == "github":
        for f in findings: sys.stdout.write(f.format_github() + "\n")
    else:
        for f in findings: sys.stdout.write(f.format_text() + "\n")
        sys.stdout.write(
            f"\n{file_count} file(s) checked. {len(errors)} error(s), {len(warnings)} warning(s).\n")

    if errors: return 2
    if warnings and args.strict: return 2
    return 1 if warnings else 0


if __name__ == "__main__":
    sys.exit(main())
