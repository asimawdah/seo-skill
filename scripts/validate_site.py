#!/usr/bin/env python3
"""Run relevant static SEO validators against one built website directory."""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Built static website directory")
    parser.add_argument("--base-url", required=True, help="Production origin, e.g. https://example.com")
    parser.add_argument("--robots", type=Path, help="Optional local robots.txt path")
    parser.add_argument("--sitemap", type=Path, help="Optional local sitemap XML path")
    parser.add_argument("--allow-block-all", action="store_true")
    parser.add_argument("--allow-missing-description", action="store_true")
    parser.add_argument("--allow-missing-h1", action="store_true")
    args = parser.parse_args()
    if not args.directory.is_dir():
        parser.error("built website directory does not exist")

    root = Path(__file__).resolve().parent
    checks: list[list[str]] = [
        [sys.executable, str(root / "validate_metadata.py"), str(args.directory),
         "--base-url", args.base_url],
        [sys.executable, str(root / "validate_jsonld.py"), str(args.directory)],
        [sys.executable, str(root / "check_internal_links.py"), str(args.directory),
         "--base-url", args.base_url],
        [sys.executable, str(root / "validate_hreflang.py"), str(args.directory),
         "--base-url", args.base_url],
    ]
    if args.allow_missing_description:
        checks[0].append("--allow-missing-description")
    if args.allow_missing_h1:
        checks[0].append("--allow-missing-h1")
    if args.robots:
        robots_command = [sys.executable, str(root / "validate_robots.py"),
                          str(args.robots), "--base-url", args.base_url]
        if args.allow_block_all:
            robots_command.append("--allow-block-all")
        checks.append(robots_command)
    if args.sitemap:
        checks.append([sys.executable, str(root / "validate_sitemap.py"),
                       str(args.sitemap), "--base-url", args.base_url])

    failed = 0
    for command in checks:
        name = Path(command[1]).name
        print(f"\n== {name} ==")
        result = subprocess.run(command, check=False)
        if result.returncode:
            failed += 1
    print(f"\nSEO preflight finished: {len(checks) - failed}/{len(checks)} checks passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
