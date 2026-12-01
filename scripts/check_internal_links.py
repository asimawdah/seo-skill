#!/usr/bin/env python3
"""Check local links and fragment targets in a built static HTML directory."""
from __future__ import annotations

import argparse
from pathlib import Path
from urllib.parse import unquote, urlsplit

from html_utils import read_html

IGNORED_SCHEMES = {"mailto", "tel", "javascript", "data", "blob"}


def resolve_target(root: Path, source: Path, href: str) -> Path | None:
    parsed = urlsplit(href)
    if parsed.scheme.lower() in IGNORED_SCHEMES:
        return None
    if not parsed.path:
        return source
    raw_path = unquote(parsed.path)
    target = (root / raw_path.lstrip("/") if raw_path.startswith("/") else source.parent / raw_path).resolve()
    candidates = [target]
    if target.is_dir() or not target.suffix:
        candidates.extend([target / "index.html", target.with_suffix(".html")])
    return next((candidate for candidate in candidates if candidate.is_file()), target)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--base-url", required=True, help="Production site origin")
    args = parser.parse_args()
    origin = urlsplit(args.base_url)
    if origin.scheme not in {"http", "https"} or not origin.hostname:
        parser.error("--base-url must be an absolute HTTP(S) URL")
    root = args.directory.resolve()
    if not root.is_dir():
        parser.error("directory does not exist")
    files = sorted(root.rglob("*.html"))
    ids_by_file: dict[Path, set[str]] = {}
    links_by_file: dict[Path, list[str]] = {}
    for file in files:
        page, _ = read_html(file)
        ids_by_file[file.resolve()] = page.ids
        links_by_file[file.resolve()] = page.links

    errors: list[str] = []
    checked = 0
    for source, links in links_by_file.items():
        for href in links:
            parsed = urlsplit(href)
            if parsed.scheme.lower() in IGNORED_SCHEMES:
                continue
            if parsed.scheme and parsed.scheme not in {"http", "https"}:
                continue
            if parsed.netloc and parsed.hostname and parsed.hostname.lower() != origin.hostname.lower():
                continue
            target = resolve_target(root, source, href)
            if target is None:
                continue
            checked += 1
            resolved = target.resolve()
            if not resolved.is_relative_to(root):
                errors.append(
                    f"{source.relative_to(root)}: internal link escapes build directory: {href}"
                )
                continue
            if not resolved.is_file():
                errors.append(f"{source.relative_to(root)}: broken internal link {href}")
                continue
            fragment = unquote(parsed.fragment)
            if fragment and resolved in ids_by_file and fragment not in ids_by_file[resolved]:
                errors.append(f"{source.relative_to(root)}: missing fragment #{fragment} in {resolved.relative_to(root)}")
    print(f"Internal link check: {len(files)} HTML file(s), {checked} local link(s), {len(errors)} issue(s).")
    for error in errors:
        print(f"ERROR: {error}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
