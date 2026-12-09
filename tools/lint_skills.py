#!/usr/bin/env python3
"""Lint the Claude Code skills, commands and agents of this workspace.

  python3 tools/lint_skills.py

Checks .claude/skills/*/SKILL.md (name, description), .claude/commands/*.md
(frontmatter closed, if present) and .claude/agents/*.md (name, description,
tools). Backtick-quoted paths under tools/, .claude/ and tests/ must exist.
Words left over from the old job-search domain are errors. Exit 1 on errors.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from lead_key import force_utf8_output, root

LEFTOVER = re.compile(r"job posting|cover letter|candidate profile|job-application|salary|seen_jobs|job_search_tracker", re.I)
LEFTOVER_CV = re.compile(r"(?<!\w)CV\b")
SPAN = re.compile(r"`([^`\n]+)`")
PATH = re.compile(r"(?<![\w./-])((?:tools|\.claude|tests)/[\w./-]*[\w/])")
SKIP_CHARS = set("*<>{}$|")
REQUIRED = {"skill": ("name", "description"), "agent": ("name", "description", "tools"), "command": ()}


def frontmatter(lines: list):
    """(fields, error). fields maps key -> text; None when there is no frontmatter."""
    if not lines or lines[0].strip() != "---":
        return None, None
    fields, current = {}, None
    for line in lines[1:]:
        if line.strip() == "---":
            return fields, None
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            current = m.group(1)
            fields[current] = m.group(2).strip().strip("|>").strip()
        elif current and line.startswith((" ", "\t")):
            fields[current] = (fields[current] + " " + line.strip()).strip()
        elif line.strip():
            return fields, f"cannot parse frontmatter line: {line.strip()[:60]}"
    return fields, "frontmatter is not closed with ---"


def lint_file(path: Path, kind: str, base: Path) -> list:
    shown = path.relative_to(base).as_posix()
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        return [f"{shown}: cannot read: {exc}"]
    errors = []
    fields, err = frontmatter(lines)
    if err:
        errors.append(f"{shown}: {err}")
    if fields is None and REQUIRED[kind]:
        errors.append(f"{shown}: missing frontmatter")
    for name in REQUIRED[kind]:
        if fields is not None and not fields.get(name):
            errors.append(f"{shown}: frontmatter needs {name}")
    for number, line in enumerate(lines, 1):
        for m in list(LEFTOVER.finditer(line)) + list(LEFTOVER_CV.finditer(line)):
            errors.append(f"{shown}:{number}: leftover old-domain wording {m.group(0)!r}")
        for span in SPAN.findall(line):
            if SKIP_CHARS & set(span):
                continue
            for ref in PATH.findall(span):
                if not (base / ref).exists():
                    errors.append(f"{shown}:{number}: referenced path does not exist: {ref}")
    return errors


def main() -> int:
    force_utf8_output()
    base = root()
    claude = base / ".claude"
    targets = (
        [(p, "skill") for p in sorted(claude.glob("skills/*/SKILL.md"))]
        + [(p, "command") for p in sorted(claude.glob("commands/*.md"))]
        + [(p, "agent") for p in sorted(claude.glob("agents/*.md"))]
    )
    errors = []
    for path, kind in targets:
        errors.extend(lint_file(path, kind, base))
    for line in errors:
        print(line)
    if errors:
        print(f"lint_skills: {len(errors)} error(s) in {len(targets)} file(s)")
        return 1
    print(f"lint_skills: OK ({len(targets)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
