#!/usr/bin/env python3
"""Validate basic metadata in a built static HTML directory; no report files are created."""
from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from html_utils import read_html


def expected_url(root: Path, file: Path, base_url: str) -> str:
    relative = file.relative_to(root)
    path = "/" + relative.as_posix()
    if relative.name.lower() == "index.html":
        path = "/" + (relative.parent.as_posix().strip("./") + "/" if relative.parent != Path(".") else "")
    elif path.endswith(".html"):
        path = path[:-5]
    return urljoin(base_url.rstrip("/") + "/", path.lstrip("/"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Built static site directory")
    parser.add_argument("--base-url", required=True, help="Canonical production origin, e.g. https://example.com")
    parser.add_argument("--allow-missing-description", action="store_true")
    parser.add_argument("--allow-missing-h1", action="store_true")
    args = parser.parse_args()
    base = urlsplit(args.base_url)
    if base.scheme not in {"http", "https"} or not base.hostname or base.path not in {"", "/"}:
        parser.error("--base-url must be an absolute origin without a path")
    if not args.directory.is_dir():
        parser.error("directory does not exist")

    files = sorted(args.directory.rglob("*.html"))
    errors: list[str] = []
    titles: dict[str, list[str]] = defaultdict(list)
    descriptions: dict[str, list[str]] = defaultdict(list)
    checked = 0
    for file in files:
        page, _ = read_html(file)
        url = expected_url(args.directory, file, args.base_url)
        noindex = any("noindex" in item.lower() or "none" in item.lower() for item in page.robots)
        if noindex:
            continue
        checked += 1
        if not page.title:
            errors.append(f"{url}: missing <title>")
        else:
            titles[page.title.casefold()].append(url)
        if not page.description and not args.allow_missing_description:
            errors.append(f"{url}: missing meta description")
        elif page.description:
            descriptions[page.description.casefold()].append(url)
        if not page.canonical:
            errors.append(f"{url}: missing canonical link")
        elif len(page.canonical) > 1:
            errors.append(f"{url}: multiple canonical links ({len(page.canonical)})")
        else:
            canonical = urljoin(url, page.canonical[0])
            parsed = urlsplit(canonical)
            if parsed.scheme not in {"http", "https"} or not parsed.hostname:
                errors.append(f"{url}: invalid canonical URL {page.canonical[0]!r}")
            elif parsed.hostname.lower() != base.hostname.lower():
                errors.append(f"{url}: canonical points outside the configured host: {canonical}")
            elif parsed.fragment:
                errors.append(f"{url}: canonical must not contain a fragment: {canonical}")
        if not page.lang:
            errors.append(f"{url}: missing html lang attribute")
        if not page.h1 and not args.allow_missing_h1:
            errors.append(f"{url}: no H1 detected (review page semantics; this is not a ranking rule)")
    for value, urls in titles.items():
        if len(urls) > 1:
            errors.append(f"duplicate title {value!r}: {', '.join(urls[:5])}")
    for value, urls in descriptions.items():
        if len(urls) > 1:
            errors.append(f"duplicate meta description {value!r}: {', '.join(urls[:5])}")

    print(f"Metadata validation: {checked} indexable HTML files checked, {len(errors)} issue(s).")
    for error in errors:
        print(f"ERROR: {error}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
