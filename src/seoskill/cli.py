"""Command-line entry point for internal site inspection."""

from __future__ import annotations

import argparse
import json
import sys

import httpx

from seoskill import __version__
from seoskill.analyzers import analyze
from seoskill.crawler import Crawler
from seoskill.safety import UnsafeURLError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="seo-skill",
        description="Collect bounded, evidence-based website observations for an SEO optimization agent.",
    )
    parser.add_argument("--version", action="version", version=f"seo-skill {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)
    inspect = subparsers.add_parser("inspect", help="Inspect a public website for internal agent use")
    inspect.add_argument("url", help="Public HTTP(S) website URL")
    inspect.add_argument("--max-pages", type=int, default=100, help="Maximum HTML pages to inspect (1-10000; default: 100)")
    inspect.add_argument(
        "--max-queued-urls",
        type=int,
        default=10_000,
        help="Maximum pending URLs in the crawl frontier (1-100000; default: 10000)",
    )
    inspect.add_argument("--max-depth", type=int, default=3, help="Maximum internal-link depth (0-20; default: 3)")
    inspect.add_argument("--timeout", type=float, default=15.0, help="Per-request timeout in seconds (default: 15)")
    inspect.add_argument("--max-bytes", type=int, default=2_000_000, help="Maximum response bytes per page (default: 2000000)")
    inspect.add_argument("--rate-limit-ms", type=int, default=150, help="Minimum delay between requests (default: 150 ms)")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command != "inspect":
        parser.error("Unknown command")
    if not 1 <= args.max_pages <= 10_000:
        parser.error("--max-pages must be between 1 and 10000")
    if not 1 <= args.max_queued_urls <= 100_000:
        parser.error("--max-queued-urls must be between 1 and 100000")
    if not 0 <= args.max_depth <= 20:
        parser.error("--max-depth must be between 0 and 20")
    if not 1 <= args.timeout <= 120:
        parser.error("--timeout must be between 1 and 120 seconds")
    if not 16_384 <= args.max_bytes <= 20_000_000:
        parser.error("--max-bytes must be between 16384 and 20000000")
    if not 0 <= args.rate_limit_ms <= 10_000:
        parser.error("--rate-limit-ms must be between 0 and 10000")

    print(f"SEO Skill {__version__}: inspecting {args.url}", file=sys.stderr)
    try:
        result = Crawler(
            max_pages=args.max_pages,
            max_queued_urls=args.max_queued_urls,
            max_depth=args.max_depth,
            timeout=args.timeout,
            max_bytes=args.max_bytes,
            rate_limit_ms=args.rate_limit_ms,
        ).crawl(args.url)
        findings = analyze(result)
    except (UnsafeURLError, httpx.HTTPError, ValueError) as exc:
        print(f"Inspection failed: {exc}", file=sys.stderr)
        return 2

    # JSON is an internal machine interface for an agent, not a user-facing audit artifact.
    sys.stdout.write(json.dumps(result.to_dict(findings), ensure_ascii=False, indent=2) + "\n")
    print(
        f"Inspection complete: {result.crawled_count} pages, {len(findings)} observations.",
        file=sys.stderr,
    )
    return 0 if result.crawled_count else 1
