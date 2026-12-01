#!/usr/bin/env python3
"""Validate all Agent Skills manifests and their local Markdown references."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / "skills"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def parse_frontmatter(content: str, path: Path) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, [f"{path}: SKILL.md must start with YAML frontmatter"]
    try:
        closing = lines.index("---", 1)
    except ValueError:
        return {}, [f"{path}: frontmatter is not closed"]
    metadata: dict[str, str] = {}
    for number, line in enumerate(lines[1:closing], start=2):
        if not line.strip() or line[:1].isspace() or line.lstrip().startswith("#"):
            continue
        key, separator, value = line.partition(":")
        if not separator:
            errors.append(f"{path}:{number}: malformed frontmatter field")
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        metadata[key.strip()] = value
    return metadata, errors


def markdown_links(path: Path) -> list[str]:
    content = path.read_text(encoding="utf-8")
    return LINK_RE.findall(content)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path, help="Specific skill directories or SKILL.md files")
    parser.add_argument("--all", action="store_true", help="Validate every skill under skills/")
    args = parser.parse_args()

    if args.paths:
        skill_files = []
        for path in args.paths:
            resolved = (ROOT / path).resolve() if not path.is_absolute() else path
            candidate = resolved / "SKILL.md" if resolved.is_dir() else resolved
            if candidate.is_file() and candidate.name == "SKILL.md":
                skill_files.append(candidate)
            else:
                print(f"ERROR: Skill manifest not found: {path}", file=sys.stderr)
                return 1
    else:
        skill_files = sorted(SKILLS_ROOT.glob("*/SKILL.md"))
        if not args.all and not skill_files:
            print("ERROR: No skill manifests found", file=sys.stderr)
            return 1

    errors: list[str] = []
    names: dict[str, Path] = {}
    descriptions: dict[str, Path] = {}
    for skill_file in skill_files:
        skill_dir = skill_file.parent
        relative = skill_file.relative_to(ROOT)
        content = skill_file.read_text(encoding="utf-8")
        lines = content.splitlines()
        metadata, parse_errors = parse_frontmatter(content, relative)
        errors.extend(parse_errors)
        name = metadata.get("name", "")
        description = metadata.get("description", "")
        if not name or len(name) > 64 or not NAME_RE.fullmatch(name):
            errors.append(f"{relative}: name must be 1-64 lowercase letters/digits/hyphens")
        elif name != skill_dir.name:
            errors.append(f"{relative}: name {name!r} does not match directory {skill_dir.name!r}")
        if not description or len(description) > 1024 or "<" in description or ">" in description:
            errors.append(f"{relative}: description must be non-empty, <=1024 chars, and contain no angle brackets")
        if name in names:
            errors.append(f"{relative}: duplicate skill name {name!r} also used by {names[name].relative_to(ROOT)}")
        else:
            names[name] = skill_file
        normalized_description = " ".join(description.casefold().split())
        if normalized_description in descriptions and normalized_description:
            errors.append(f"{relative}: duplicate description also used by {descriptions[normalized_description].relative_to(ROOT)}")
        else:
            descriptions[normalized_description] = skill_file
        if len(lines) > 500:
            errors.append(f"{relative}: SKILL.md exceeds 500 lines ({len(lines)})")
        body = "\n".join(lines)
        if not re.search(r"(?m)^#\s+\S", body):
            errors.append(f"{relative}: missing H1 title")
        for resource_dir in ("scripts", "references", "assets"):
            resource = skill_dir / resource_dir
            if resource.is_dir():
                nested = [item for item in resource.rglob("*") if item.is_dir() and item != resource]
                if nested:
                    errors.append(f"{relative}: {resource_dir}/ must contain flat files, found nested directories")

    checked_markdown = sorted(SKILLS_ROOT.rglob("*.md"))
    for markdown in checked_markdown:
        for raw_target in markdown_links(markdown):
            target = raw_target.strip().split("#", 1)[0]
            if not target or target.startswith(("https://", "http://", "mailto:", "tel:")):
                continue
            resolved = (markdown.parent / target).resolve()
            if not resolved.exists():
                errors.append(f"{markdown.relative_to(ROOT)}: broken local link -> {target}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"Skill validation failed: {len(errors)} issue(s) across {len(skill_files)} manifest(s).", file=sys.stderr)
        return 1
    print(f"Skill validation passed: {len(skill_files)} manifest(s), {len(checked_markdown)} Markdown file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
