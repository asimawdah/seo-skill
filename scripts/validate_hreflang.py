#!/usr/bin/env python3
"""Validate hreflang link syntax, duplicates, and local reciprocal alternates in a static build."""
from __future__ import annotations

import argparse
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from html_utils import read_html

LANG_RE = re.compile(r"^(?:[a-zA-Z]{2,3}(?:-[a-zA-Z0-9]{2,8})*|x-default)$")


def route_url(root: Path, file: Path, base_url: str) -> str:
    relative = file.relative_to(root)
    if relative.name.lower() == "index.html":
        path = "/" + (relative.parent.as_posix().strip("./") + "/" if relative.parent != Path(".") else "")
    else:
        path = "/" + relative.with_suffix("").as_posix()
    return urljoin(base_url.rstrip("/") + "/", path.lstrip("/"))


def local_file(root: Path, url: str, base_host: str) -> Path | None:
    parsed = urlsplit(url)
    if parsed.hostname and parsed.hostname.lower() != base_host.lower():
        return None
    path = (root / parsed.path.lstrip("/")).resolve()
    candidates = [path]
    if path.is_dir() or not path.suffix:
        candidates.extend([path / "index.html", path.with_suffix(".html")])
    return next((item.resolve() for item in candidates if item.is_file()), None)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Built static site directory")
    parser.add_argument("--base-url", required=True, help="Canonical production origin")
    args = parser.parse_args()
    base = urlsplit(args.base_url)
    if base.scheme not in {"http", "https"} or not base.hostname:
        parser.error("--base-url must be an absolute HTTP(S) URL")
    root = args.directory.resolve()
    if not root.is_dir():
        parser.error("directory does not exist")
    pages = {}
    errors: list[str] = []
    for file in sorted(root.rglob("*.html")):
        page, _ = read_html(file)
        url = route_url(root, file, args.base_url)
        pages[file.resolve()] = (url, page)

    reverse: dict[Path, dict[str, str]] = {}
    for file, (url, page) in pages.items():
        langs: dict[str, str] = {}
        for language, href in page.hreflang:
            language = language.strip()
            if not LANG_RE.fullmatch(language):
                errors.append(f"{url}: invalid hreflang language tag {language!r}")
                continue
            if language in langs and langs[language] != href:
                errors.append(f"{url}: conflicting hreflang URLs for {language}")
            langs[language] = href
            target = urlsplit(urljoin(url, href))
            if target.scheme not in {"http", "https"} or not target.hostname or target.fragment:
                errors.append(f"{url}: invalid hreflang URL for {language}: {href}")
        if langs.count("x-default") > 1:
            errors.append(f"{url}: more than one x-default entry")
        reverse[file] = langs

    for source, alternates in reverse.items():
        source_url, source_page = pages[source]
        for language, href in alternates.items():
            destination = local_file(root, urljoin(source_url, href), base.hostname)
            if destination is None or destination not in pages or destination == source:
                continue
            expected_back = source_url
            destination_alternates = reverse[destination]
            if not any(urljoin(pages[destination][0], value) == expected_back for value in destination_alternates.values()):
                errors.append(
                    f"{source_url}: hreflang {language} target {href} does not link back to {expected_back}"
                )

    checked = sum(len(value) for value in reverse.values())
    print(f"Hreflang validation: {len(pages)} HTML file(s), {checked} alternate(s), {len(errors)} issue(s).")
    for error in errors:
        print(f"ERROR: {error}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
