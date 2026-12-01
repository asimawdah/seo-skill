#!/usr/bin/env python3
"""Validate Agent Skills frontmatter, naming, line count, and local Markdown links."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "seo-optimizer"
SKILL_FILE = SKILL_DIR / "SKILL.md"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def fail(message: str) -> int:
    print(f"ERROR: {message}", file=sys.stderr)
    return 1


def main() -> int:
    if not SKILL_FILE.is_file():
        return fail(f"Missing {SKILL_FILE.relative_to(ROOT)}")

    content = SKILL_FILE.read_text(encoding="utf-8")
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        return fail("SKILL.md must start with YAML frontmatter")
    try:
        closing = lines.index("---", 1)
    except ValueError:
        return fail("SKILL.md frontmatter is not closed")

    frontmatter = lines[1:closing]
    metadata: dict[str, str] = {}
    for line in frontmatter:
        if not line or line[:1].isspace() or line.lstrip().startswith("#"):
            continue
        key, separator, value = line.partition(":")
        if separator:
            metadata[key.strip()] = value.strip().strip('"\'')
    name = metadata.get("name", "")
    description = metadata.get("description", "")
    if name != SKILL_DIR.name or not NAME_RE.fullmatch(name):
        return fail(f"Skill name must be valid and match directory name ({SKILL_DIR.name})")
    if not description or len(description) > 1024 or "<" in description or ">" in description:
        return fail("Skill description must be non-empty, <=1024 characters, and contain no angle brackets")
    if len(lines) > 500:
        return fail(f"Keep SKILL.md under 500 lines (found {len(lines)})")

    missing: list[str] = []
    markdown_files = [SKILL_FILE, *sorted((SKILL_DIR / "references").glob("*.md"))]
    for markdown in markdown_files:
        text_content = markdown.read_text(encoding="utf-8")
        for raw_target in LINK_RE.findall(text_content):
            target = raw_target.strip().split("#", 1)[0]
            if not target or target.startswith(("https://", "http://", "mailto:")):
                continue
            resolved = (markdown.parent / target).resolve()
            if not resolved.exists():
                missing.append(f"{markdown.relative_to(ROOT)} -> {target}")
    if missing:
        return fail("Broken local Markdown links:\n- " + "\n- ".join(missing))

    reference_count = len(list((SKILL_DIR / "references").glob("*.md")))
    print(f"Skill validation passed: {name} ({len(lines)} lines, {reference_count} references).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
