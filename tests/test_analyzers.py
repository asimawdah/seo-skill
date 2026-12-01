from seoskill.analyzers import analyze
from seoskill.models import CrawlResult, PageData


def make_page(url: str, title: str | None) -> PageData:
    return PageData(
        url=url,
        status_code=200,
        content_type="text/html",
        elapsed_ms=350,
        bytes_downloaded=500,
        title=title,
        description="Same description",
        h1=["A heading"],
        canonical=url,
        html_lang="en",
        viewport="width=device-width",
        word_count=140,
        images=[{"src": "image.png", "alt": ""}],
    )


def test_detects_missing_title_and_duplicate_descriptions() -> None:
    result = CrawlResult(
        target_url="https://example.com",
        final_url="https://example.com",
        started_at="2026-12-01T00:00:00+00:00",
        duration_ms=200,
        max_pages=10,
        max_depth=2,
        pages=[make_page("https://example.com/one", None), make_page("https://example.com/two", "Page two")],
        robots_status=200,
        sitemap_urls=["https://example.com/sitemap.xml"],
    )
    findings = analyze(result)
    codes = {finding.code for finding in findings}
    assert "page.title_missing" in codes
    assert "site.duplicate_description" in codes
    assert all(finding.priority_score >= 0 for finding in findings)


def test_noindex_is_reported_as_information_not_automatically_removed() -> None:
    page = make_page("https://example.com/private", "Private")
    page.meta_robots = "noindex,follow"
    result = CrawlResult(
        target_url="https://example.com",
        final_url="https://example.com",
        started_at="now",
        duration_ms=1,
        max_pages=10,
        max_depth=1,
        pages=[page],
        robots_status=200,
        sitemap_urls=[],
    )
    item = next(f for f in analyze(result) if f.code == "page.noindex")
    assert item.severity == "info"
    assert "intentional" in item.recommendation


def test_https_not_configured_is_high_severity() -> None:
    result = CrawlResult(
        target_url="http://example.com",
        final_url="http://example.com",
        started_at="now",
        duration_ms=1,
        max_pages=1,
        max_depth=0,
        pages=[],
    )
    finding = next(f for f in analyze(result) if f.code == "site.not_https")
    assert finding.severity == "high"


def test_x_robots_tag_noindex_is_detected() -> None:
    page = make_page("https://example.com/private", "Private")
    page.x_robots_tag = "googlebot: noindex, nofollow"
    result = CrawlResult(
        target_url="https://example.com",
        final_url="https://example.com",
        started_at="now",
        duration_ms=1,
        max_pages=10,
        max_depth=1,
        pages=[page],
        robots_status=200,
        sitemap_urls=[],
    )
    item = next(f for f in analyze(result) if f.code == "page.noindex")
    assert "googlebot: noindex" in item.evidence
