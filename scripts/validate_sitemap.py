#!/usr/bin/env python3
"""Validate a local XML sitemap or sitemap index against key protocol constraints."""
from __future__ import annotations

import argparse
import datetime as dt
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

MAX_BYTES = 52_428_800
MAX_URLS = 50_000


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def valid_lastmod(value: str) -> bool:
    candidate = value.strip()
    try:
        if len(candidate) == 10:
            dt.date.fromisoformat(candidate)
        else:
            dt.datetime.fromisoformat(candidate.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sitemap", type=Path, help="Local sitemap XML file")
    parser.add_argument("--base-url", help="Expected site origin; rejects cross-host sitemap locations")
    args = parser.parse_args()
    if not args.sitemap.is_file():
        parser.error("sitemap file does not exist")
    raw = args.sitemap.read_bytes()
    if len(raw) > MAX_BYTES:
        parser.error("sitemap exceeds 50 MiB")
    upper = raw.upper()
    if b"<!DOCTYPE" in upper or b"<!ENTITY" in upper:
        parser.error("DTD/entity declarations are not accepted")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        print(f"ERROR: Invalid XML: {exc}")
        return 1
    kind = local_name(root.tag)
    if kind not in {"urlset", "sitemapindex"}:
        print(f"ERROR: Expected urlset or sitemapindex root, got {kind!r}")
        return 1
    expected_host = None
    if args.base_url:
        base = urlsplit(args.base_url)
        if base.scheme not in {"http", "https"} or not base.hostname:
            parser.error("--base-url must be an absolute HTTP(S) URL")
        expected_host = base.hostname.lower()

    errors: list[str] = []
    locs: list[str] = []
    expected_child = "url" if kind == "urlset" else "sitemap"
    for container in list(root):
        if local_name(container.tag) != expected_child:
            errors.append(f"Unexpected child element {local_name(container.tag)!r}; expected {expected_child}")
            continue
        loc = next((child.text.strip() for child in list(container) if local_name(child.tag) == "loc" and child.text), "")
        if not loc:
            errors.append(f"{expected_child} entry is missing loc")
            continue
        parsed = urlsplit(loc)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            errors.append(f"Invalid absolute HTTP(S) loc: {loc}")
            continue
        if parsed.username or parsed.password or parsed.fragment:
            errors.append(f"Credentials/fragments are not allowed in sitemap loc: {loc}")
            continue
        if expected_host and parsed.hostname.lower() != expected_host:
            errors.append(f"Cross-host sitemap loc: {loc}")
            continue
        if kind == "urlset":
            for child in list(container):
                if local_name(child.tag) == "lastmod" and child.text and not valid_lastmod(child.text):
                    errors.append(f"Invalid lastmod value for {loc}: {child.text.strip()}")
        locs.append(loc)

    duplicates = len(locs) - len(set(locs))
    if duplicates:
        errors.append(f"{duplicates} duplicate loc value(s)")
    if len(locs) > MAX_URLS:
        errors.append(f"{kind} has {len(locs)} locations; maximum is 50,000")

    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        return 1
    print(f"Sitemap validation passed: {kind}, {len(locs)} unique location(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
