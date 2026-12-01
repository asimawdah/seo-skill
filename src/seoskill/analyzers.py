"""Evidence-based on-page and site-level checks."""

from __future__ import annotations

import re
from collections import defaultdict
from urllib.parse import urljoin, urlsplit

from seoskill.models import CrawlResult, Finding, PageData


def analyze(result: CrawlResult) -> list[Finding]:
    findings: list[Finding] = []
    for page in result.pages:
        findings.extend(_analyze_page(page, result.final_url))
    findings.extend(_analyze_duplicates(result.pages))
    if urlsplit(result.final_url).scheme != "https":
        findings.append(Finding(
            code="site.not_https", title="Website does not use HTTPS", severity="high",
            category="security", url=result.final_url,
            description="The final crawl origin uses plain HTTP.", evidence=result.final_url,
            recommendation="Configure TLS, redirect HTTP requests to HTTPS, and update canonical URLs and internal links.",
            impact=5, effort=3,
        ))
    if result.robots_status in {None, 404, 410}:
        findings.append(Finding(
            code="site.robots_missing", title="robots.txt was not found", severity="low",
            category="crawlability", url=urljoin(result.final_url, "/robots.txt"),
            description="No robots.txt response was available at the origin root.",
            evidence=f"HTTP status: {result.robots_status}",
            recommendation="Publish a valid robots.txt file when you need to define crawler access or advertise sitemap locations. Do not use it as a substitute for noindex.",
            impact=2, effort=1,
        ))
    if not result.sitemap_urls:
        findings.append(Finding(
            code="site.sitemap_missing", title="No XML sitemap was discovered", severity="low",
            category="crawlability", url=urljoin(result.final_url, "/sitemap.xml"),
            description="The crawler did not discover a working XML sitemap from robots.txt or /sitemap.xml.",
            evidence="No sitemap URL returned a valid XML response.",
            recommendation="Create and submit an XML sitemap containing canonical, indexable URLs. A sitemap is a discovery aid, not an indexing guarantee.",
            impact=2, effort=2,
        ))
    return sorted(findings, key=lambda item: (item.priority_score, item.code), reverse=True)


def _analyze_page(page: PageData, site_url: str) -> list[Finding]:
    findings: list[Finding] = []
    url = page.url
    if page.status_code >= 400:
        findings.append(Finding(
            code="page.http_error", title=f"Page returns HTTP {page.status_code}", severity="high",
            category="crawlability", url=url, description="A discovered URL returned an error status.",
            evidence=f"HTTP {page.status_code}",
            recommendation="Confirm whether the URL should exist. Restore it, redirect it to the closest relevant replacement, or remove internal links that point to it.",
            impact=5, effort=2,
        ))
        return findings
    if page.redirect_chain:
        findings.append(Finding(
            code="page.redirected", title="Internal URL redirects", severity="medium",
            category="crawlability", url=url, description="An internal link resolves through a redirect.",
            evidence=" -> ".join([url, *page.redirect_chain]),
            recommendation="Update internal links and sitemap entries to point directly to the final canonical destination.",
            impact=3, effort=1,
        ))
    if not (page.title or "").strip():
        findings.append(_finding("page.title_missing", "Missing page title", "high", "on-page", url,
            "The HTML document does not contain a non-empty title element.", "<title> not found or empty.",
            "Add a distinct, descriptive title that accurately summarizes the page. Avoid boilerplate titles across the site.", 4, 1))
    if not (page.description or "").strip():
        findings.append(_finding("page.description_missing", "Missing meta description", "medium", "on-page", url,
            "The page does not expose a meta description.", "meta[name=description] not found or empty.",
            "Add a concise, page-specific summary. Search engines may choose a different snippet, so keep the page copy useful too.", 3, 1))
    if not page.h1:
        findings.append(_finding("page.h1_missing", "Missing main heading", "medium", "content", url,
            "No H1 heading was detected in the HTML source.", "0 H1 elements detected.",
            "Add a visible primary heading that clearly describes the page topic and matches the page content.", 3, 1))
    elif len(page.h1) > 1:
        findings.append(_finding("page.multiple_h1", "Multiple H1 headings", "low", "content", url,
            "More than one H1 was detected. This is a structure and clarity review, not a hard search-engine rule.",
            f"H1 count: {len(page.h1)}; headings: {' | '.join(page.h1[:5])}",
            "Review the heading hierarchy and make the primary page topic obvious. Multiple H1s can be valid HTML; do not remove them blindly.", 2, 1))
    if not page.canonical:
        findings.append(_finding("page.canonical_missing", "Canonical URL is not declared", "medium", "indexing", url,
            "No rel=canonical link was detected in the HTML.", "link[rel~=canonical] not found.",
            "Declare the preferred absolute URL when duplicate or parameterized versions are possible. Check that it is self-consistent and indexable.", 3, 2))
    elif page.canonical:
        canonical_url = urljoin(page.final_url or url, page.canonical)
        if urlsplit(canonical_url).netloc and urlsplit(canonical_url).netloc.lower() != urlsplit(site_url).netloc.lower():
            findings.append(_finding("page.external_canonical", "Canonical points to another host", "high", "indexing", url,
                "The canonical URL resolves to a different host from the audited site.", canonical_url,
                "Verify that this cross-domain canonical is intentional. Otherwise, point it to the preferred URL on this site.", 4, 2))
    if not page.html_lang:
        findings.append(_finding("page.lang_missing", "HTML language is not declared", "low", "accessibility", url,
            "The root HTML element has no lang attribute.", "<html lang=...> not detected.",
            "Set the document language using a valid BCP 47 language tag, for example lang=\"en\" or lang=\"ar\".", 2, 1))
    if not page.viewport:
        findings.append(_finding("page.viewport_missing", "Mobile viewport is not configured", "medium", "experience", url,
            "No viewport meta tag was detected.", "meta[name=viewport] not found.",
            "Add a responsive viewport declaration and verify the page at common mobile widths.", 3, 1))
    missing_alt = sum(1 for image in page.images if image.get("alt") is None)
    empty_alt = sum(1 for image in page.images if image.get("alt") == "")
    if missing_alt:
        findings.append(_finding("page.image_alt_missing", "Images are missing alt attributes", "medium", "accessibility", url,
            "One or more images have no alt attribute.", f"Images without alt attribute: {missing_alt} of {len(page.images)}.",
            "Add concise alternative text to informative images. Use alt=\"\" for decorative images so assistive technology can skip them.", 3, 2))
    if empty_alt and not missing_alt:
        findings.append(_finding("page.image_alt_empty", "Images use empty alt text", "info", "accessibility", url,
            "All detected images include alt attributes, but some are intentionally or accidentally empty.",
            f"Images with empty alt text: {empty_alt}.",
            "Confirm that empty alt values are used only for decorative images.", 1, 1))
    robots_directives = ",".join(value for value in (page.meta_robots, page.x_robots_tag) if value)
    if robots_directives and re.search(r"\b(?:noindex|none)\b", robots_directives, re.IGNORECASE):
        findings.append(_finding("page.noindex", "Page explicitly requests no indexing", "info", "indexing", url,
            "A robots meta or X-Robots-Tag directive contains noindex or none.", robots_directives,
            "Confirm that excluding this page from search results is intentional. Do not remove noindex from private, duplicate, or utility pages without a policy review.", 3, 1))
    if page.schema_errors:
        findings.append(_finding("page.schema_invalid_json", "Invalid JSON-LD block detected", "medium", "structured-data", url,
            "At least one JSON-LD script could not be parsed as JSON.", f"Invalid JSON-LD blocks: {page.schema_errors}.",
            "Fix JSON syntax, then validate the structured data against the relevant Schema.org type and search-feature requirements.", 3, 2))
    if page.word_count < 80:
        findings.append(_finding("page.low_text_content", "Very little text was found in the HTML source", "low", "content", url,
            "The extracted HTML contains fewer than 80 words. This heuristic can miss JavaScript-rendered or intentionally visual pages.",
            f"Extracted words: {page.word_count}; truncated: {page.truncated}.",
            "Check the rendered page and confirm that its purpose, key information, and useful content are accessible to users and crawlers. Do not add filler text to reach a word target.", 2, 2))
    if page.elapsed_ms >= 2500:
        findings.append(_finding("page.slow_response", "Slow document response observed", "medium", "performance", url,
            "The HTML document response took 2.5 seconds or longer during this crawl. This is a single lab observation, not a Core Web Vitals measurement.",
            f"Response time: {page.elapsed_ms} ms.",
            "Measure repeat requests and field data first. Investigate server response time, caching, database work, and CDN configuration.", 3, 3))
    return findings


def _analyze_duplicates(pages: list[PageData]) -> list[Finding]:
    findings: list[Finding] = []
    for attribute, code, title in (
        ("title", "site.duplicate_title", "Duplicate page titles"),
        ("description", "site.duplicate_description", "Duplicate meta descriptions"),
    ):
        groups: dict[str, list[str]] = defaultdict(list)
        for page in pages:
            value = getattr(page, attribute)
            if value and value.strip():
                groups[" ".join(value.lower().split())].append(page.url)
        for value, urls in groups.items():
            if len(urls) > 1:
                findings.append(Finding(
                    code=code, title=title, severity="medium", category="on-page", url=urls[0],
                    description=f"The same {attribute} value appears on {len(urls)} crawled pages.",
                    evidence=f"Value: {value[:160]} | URLs: {', '.join(urls[:8])}",
                    recommendation=f"Write a unique, accurate {attribute} for each page where the pages serve different purposes. Consolidate or canonicalize true duplicates rather than mechanically changing text.",
                    impact=3, effort=2,
                ))
    return findings


def _finding(
    code: str, title: str, severity: str, category: str, url: str, description: str,
    evidence: str, recommendation: str, impact: int, effort: int,
) -> Finding:
    return Finding(code, title, severity, category, url, description, evidence, recommendation, impact, effort)  # type: ignore[arg-type]
