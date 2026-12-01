"""Command-line entry point."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import httpx

from seoskill import __version__
from seoskill.analyzers import analyze
from seoskill.crawler import Crawler
from seoskill.reporting import health_score, to_json, to_markdown
from seoskill.safety import UnsafeURLError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="seo-skill",
        description="Crawl a public website and produce an evidence-based SEO action plan.",
    )
    parser.add_argument("--version", action="version", version=f"seo-skill {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)
    audit = subparsers.add_parser("audit", help="Audit a website")
    audit.add_argument("url", help="Public HTTP(S) website URL")
    audit.add_argument("--max-pages", type=int, default=100, help="Maximum HTML pages to crawl (1-10000; default: 100)")
    audit.add_argument("--max-depth", type=int, default=3, help="Maximum internal-link depth (0-20; default: 3)")
    audit.add_argument("--timeout", type=float, default=15.0, help="Per-request timeout in seconds (default: 15)")
    audit.add_argument("--max-bytes", type=int, default=2_000_000, help="Maximum response bytes per page (default: 2000000)")
    audit.add_argument("--rate-limit-ms", type=int, default=150, help="Minimum delay between requests (default: 150 ms)")
    audit.add_argument("--format", choices=("markdown", "json"), default="markdown", help="Report format")
    audit.add_argument("--output", type=Path, help="Write the report to a file instead of stdout")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command != "audit":
        parser.error("Unknown command")
    if not 1 <= args.max_pages <= 10_000:
        parser.error("--max-pages must be between 1 and 10000")
    if not 0 <= args.max_depth <= 20:
        parser.error("--max-depth must be between 0 and 20")
    if not 1 <= args.timeout <= 120:
        parser.error("--timeout must be between 1 and 120 seconds")
    if not 16_384 <= args.max_bytes <= 20_000_000:
        parser.error("--max-bytes must be between 16384 and 20000000")
    if not 0 <= args.rate_limit_ms <= 10_000:
        parser.error("--rate-limit-ms must be between 0 and 10000")

    print(f"SEO Skill {__version__}: auditing {args.url}", file=sys.stderr)
    try:
        result = Crawler(
            max_pages=args.max_pages,
            max_depth=args.max_depth,
            timeout=args.timeout,
            max_bytes=args.max_bytes,
            rate_limit_ms=args.rate_limit_ms,
        ).crawl(args.url)
        findings = analyze(result)
    except (UnsafeURLError, httpx.HTTPError, ValueError) as exc:
        print(f"Audit failed: {exc}", file=sys.stderr)
        return 2

    report = to_json(result, findings) if args.format == "json" else to_markdown(result, findings)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
        print(f"Report written to {args.output}", file=sys.stderr)
    else:
        sys.stdout.write(report)
    print(
        f"Completed: {result.crawled_count} pages, {len(findings)} findings, "
        f"heuristic score {health_score(findings)}/100.",
        file=sys.stderr,
    )
    return 0 if result.crawled_count else 1
