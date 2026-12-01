"""Portable JSON and Markdown report generation."""

from __future__ import annotations

import json
from collections import Counter
from datetime import UTC, datetime

from seoskill.models import CrawlResult, Finding


def health_score(findings: list[Finding]) -> int:
    """Return a heuristic issue score (not a Google score or ranking prediction)."""
    penalties = {"critical": 18, "high": 10, "medium": 5, "low": 2, "info": 0}
    return max(0, 100 - sum(penalties[item.severity] for item in findings))


def to_json(result: CrawlResult, findings: list[Finding]) -> str:
    return json.dumps(result.to_dict(findings), ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def to_markdown(result: CrawlResult, findings: list[Finding]) -> str:
    counts = Counter(item.severity for item in findings)
    score = health_score(findings)
    lines = [
        "# SEO Skill audit report", "",
        f"- **Target:** {result.target_url}",
        f"- **Final URL:** {result.final_url}",
        f"- **Generated:** {datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC')}",
        f"- **Pages crawled:** {result.crawled_count}",
        f"- **Crawl duration:** {result.duration_ms} ms",
        f"- **Heuristic issue score:** {score}/100 (not a search-engine score)", "",
        "## Executive summary", "",
        f"Found **{len(findings)} findings**: {counts['critical']} critical, {counts['high']} high, "
        f"{counts['medium']} medium, {counts['low']} low, and {counts['info']} informational.",
        "Priorities are triage guidance based on impact, effort, and confidence; validate recommendations against the site's goals.", "",
        "## Highest-priority actions", "",
    ]
    for index, finding in enumerate(findings[:15], start=1):
        lines.extend([
            f"### {index}. [{finding.severity.upper()}] {finding.title}",
            f"- **Category:** {finding.category}",
            f"- **URL:** {finding.url or 'Site-wide'}",
            f"- **Priority score:** {finding.priority_score}",
            f"- **Evidence:** {finding.evidence}",
            f"- **Why it matters:** {finding.description}",
            f"- **Recommended action:** {finding.recommendation}", "",
        ])
    if len(findings) > 15:
        lines.extend([f"_{len(findings) - 15} additional findings are included in the JSON report._", ""])
    lines.extend(["## Crawl details", "", f"- robots.txt status: {result.robots_status}",
                  f"- Sitemaps discovered: {len(result.sitemap_urls)}", f"- Crawl errors: {len(result.errors)}",
                  f"- URLs skipped: {result.skipped_count}", ""])
    if result.errors:
        lines.extend(["### Errors", ""])
        for error in result.errors[:25]:
            lines.append(f"- `{error.url}` — {error.message}")
        lines.append("")
    lines.extend(["## Methodology and limitations", "",
        "This report evaluates observable HTML and HTTP responses from a bounded, robots-aware crawl. "
        "It does not access Search Console, analytics, backlink indexes, browser-rendered JavaScript, or real-user Core Web Vitals unless a future integration is configured. "
        "A detected issue is not proof of a ranking penalty, and no score predicts a search position.", ""])
    return "\n".join(lines)
