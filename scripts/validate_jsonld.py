#!/usr/bin/env python3
"""Check JSON-LD syntax and basic context/type presence in local HTML files."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from html_utils import read_html


def has_type(value: object) -> bool:
    if isinstance(value, list):
        return any(has_type(item) for item in value)
    if isinstance(value, dict):
        if value.get("@type"):
            return True
        return has_type(value.get("@graph"))
    return False


def has_context(value: object) -> bool:
    if isinstance(value, list):
        return any(has_context(item) for item in value)
    if isinstance(value, dict):
        return bool(value.get("@context")) or has_context(value.get("@graph"))
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="HTML file or directory containing built HTML")
    args = parser.parse_args()
    files = [args.path] if args.path.is_file() else sorted(args.path.rglob("*.html"))
    if not files or any(not item.is_file() for item in files):
        parser.error("path must be an HTML file or directory containing HTML files")
    errors: list[str] = []
    blocks = 0
    for file in files:
        page, _ = read_html(file)
        for index, source in enumerate(page.jsonld, start=1):
            if not source:
                errors.append(f"{file}: JSON-LD block {index} is empty")
                continue
            blocks += 1
            try:
                data = json.loads(source)
            except json.JSONDecodeError as exc:
                errors.append(f"{file}: JSON-LD block {index} is invalid JSON at line {exc.lineno}, column {exc.colno}")
                continue
            if not has_context(data):
                errors.append(f"{file}: JSON-LD block {index} has no @context")
            if not has_type(data):
                errors.append(f"{file}: JSON-LD block {index} has no @type")
    print(f"JSON-LD validation: {len(files)} HTML file(s), {blocks} block(s), {len(errors)} issue(s).")
    for error in errors:
        print(f"ERROR: {error}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
