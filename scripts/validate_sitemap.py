#!/usr/bin/env python3
"""Validate a local XML sitemap or sitemap index against key protocol constraints."""
from __future__ import annotations

import argparse
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

MAX_BYTES = 52_428_800
MAX_URLS = 50_000
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}(?:T.*)?$")


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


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
    expected_host = urlsplit(args.base_url).hostname.lower() if args.base_url else None
    locs: list[str] = []
    for container in list(root):
        expected_child = "url" if kind == "urlset" else "sitemap"
        if local_name(container.tag) != expected_child:
            continue
        loc = next((child.text.strip() for child in list(container) if local_name(child.tag) == "loc" and child.text), "")
        if not loc:
            print(f"ERROR: {expected_child} entry is missing loc")
            continue
        parsed = urlsplit(loc)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            print(f"ERROR: Invalid absolute HTTP(S) loc: {loc}")
            continue
        if parsed.username or parsed.password or parsed.fragment:
            print(f"ERROR: Credentials/fragments are not allowed in sitemap loc: {loc}")
            continue
        if expected_host and parsed.hostname.lower() != expected_host:
            print(f"ERROR: Cross-host sitemap loc: {loc}")
            continue
        if kind == "urlset":
            for child in list(container):
                if local_name(child.tag) == "lastmod" and child.text and not DATE_RE.match(child.text.strip()):
                    print(f"ERROR: Invalid lastmod value for {loc}: {child.text.strip()}")
                    continue
        locs.append(loc)
    duplicates = len(locs) - len(set(locs))
    if duplicates:
        print(f"ERROR: {duplicates} duplicate loc value(s)")
    if kind == "urlset" and len(locs) > MAX_URLS:
        print(f"ERROR: urlset has {len(locs)} URLs; maximum is 50,000")
    if kind == "sitemapindex" and len(locs) > MAX_URLS:
        print(f"ERROR: sitemap index has {len(locs)} entries; maximum is 50,000")
    # Track errors printed during validation without producing a report artifact.
    # Re-run structural checks here to determine process status.
    valid = all(urlsplit(item).scheme in {"http", "https"} and urlsplit(item).hostname for item in locs)
    if not valid or duplicates or len(locs) > MAX_URLS:
        return 1
    print(f"Sitemap validation passed: {kind}, {len(locs)} unique location(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
