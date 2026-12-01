#!/usr/bin/env python3
"""Check robots.txt syntax and identify potentially site-wide crawl blocks."""
from __future__ import annotations

import argparse
from pathlib import Path
from urllib.parse import urlsplit

KNOWN = {"user-agent", "allow", "disallow", "sitemap", "crawl-delay", "host"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("robots", type=Path, help="Local robots.txt file")
    parser.add_argument("--base-url", help="Expected site origin for sitemap declarations")
    parser.add_argument("--allow-block-all", action="store_true", help="Allow a wildcard Disallow: / policy")
    args = parser.parse_args()
    if not args.robots.is_file():
        parser.error("robots.txt file does not exist")
    expected_host = None
    if args.base_url:
        base = urlsplit(args.base_url)
        if base.scheme not in {"http", "https"} or not base.hostname:
            parser.error("--base-url must be an absolute HTTP(S) URL")
        expected_host = base.hostname.lower()

    text = args.robots.read_text(encoding="utf-8", errors="replace")
    errors: list[str] = []
    warnings: list[str] = []
    current_agents: list[str] = []
    saw_rule = False
    block_all = False
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        key, sep, value = line.partition(":")
        if not sep:
            errors.append(f"line {number}: expected directive:value")
            continue
        key = key.strip().lower()
        value = value.strip()
        if key not in KNOWN:
            warnings.append(f"line {number}: unknown directive {key!r}")
            continue
        if key == "user-agent":
            if not value:
                errors.append(f"line {number}: empty User-agent")
                continue
            if saw_rule:
                current_agents = []
                saw_rule = False
            current_agents.append(value.lower())
        elif key in {"allow", "disallow"}:
            saw_rule = True
            if not current_agents:
                warnings.append(f"line {number}: {key} appears before any User-agent")
            if key == "disallow" and value == "/" and "*" in current_agents:
                block_all = True
        elif key == "sitemap":
            parsed = urlsplit(value)
            if parsed.scheme not in {"http", "https"} or not parsed.hostname:
                errors.append(f"line {number}: Sitemap must be an absolute HTTP(S) URL")
            elif expected_host and parsed.hostname.lower() != expected_host:
                warnings.append(f"line {number}: Sitemap points to another host ({parsed.hostname})")
        elif key == "crawl-delay":
            try:
                if float(value) < 0:
                    raise ValueError
            except ValueError:
                errors.append(f"line {number}: Crawl-delay must be a non-negative number")
    if block_all and not args.allow_block_all:
        errors.append("Wildcard Disallow: / blocks all crawling; confirm this is intentional or use --allow-block-all")
    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")
    if not errors:
        print(f"robots.txt validation passed: {len(text.splitlines())} line(s), {len(warnings)} warning(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
