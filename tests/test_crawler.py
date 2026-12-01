import httpx
import pytest

import seoskill.crawler as crawler_module
from seoskill.crawler import Crawler


HOME = """<!doctype html><html lang="en"><head><title>Home</title>
<meta name="description" content="Home page"><meta name="viewport" content="width=device-width">
<link rel="canonical" href="https://example.com/"></head><body><h1>Home</h1>
<a href="/about">About us</a></body></html>"""
ABOUT = """<!doctype html><html lang="en"><head><title>About</title>
<meta name="description" content="About page"><meta name="viewport" content="width=device-width">
<link rel="canonical" href="https://example.com/about"></head><body><h1>About</h1>
<p>About this example business.</p></body></html>"""


def test_crawls_internal_pages_respects_limits_and_collects_metadata(monkeypatch) -> None:
    monkeypatch.setattr(
        crawler_module,
        "validate_url_and_resolve",
        lambda value: (value.split("#", 1)[0], ("93.184.216.34",)),
    )

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(404, request=request)
        if request.url.path == "/sitemap.xml":
            return httpx.Response(404, request=request)
        if request.url.path == "/":
            return httpx.Response(200, headers={"content-type": "text/html; charset=utf-8"}, text=HOME, request=request)
        if request.url.path == "/about":
            return httpx.Response(200, headers={"content-type": "text/html; charset=utf-8"}, text=ABOUT, request=request)
        return httpx.Response(404, request=request)

    crawler = Crawler(max_pages=2, max_depth=1, rate_limit_ms=0, transport=httpx.MockTransport(handler))
    result = crawler.crawl("https://example.com/")
    assert result.crawled_count == 2
    assert result.max_pages == 2
    assert result.max_depth == 1
    assert {page.title for page in result.pages} == {"Home", "About"}
    about = next(page for page in result.pages if page.url.endswith("/"))
    assert about.links == [{"href": "/about", "text": "About us"}]
    assert result.robots_status == 404


def test_disallowed_robots_stops_before_fetching_pages(monkeypatch) -> None:
    monkeypatch.setattr(
        crawler_module,
        "validate_url_and_resolve",
        lambda value: (value.split("#", 1)[0], ("93.184.216.34",)),
    )
    requests: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request.url.path)
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nDisallow: /", request=request)
        return httpx.Response(200, headers={"content-type": "text/html"}, text=HOME, request=request)

    result = Crawler(rate_limit_ms=0, transport=httpx.MockTransport(handler)).crawl("https://example.com/")
    assert result.crawled_count == 0
    assert requests == ["/robots.txt"]


def test_tracks_same_host_redirect_chain(monkeypatch) -> None:
    validated_urls: list[str] = []

    def fake_validate(value: str) -> tuple[str, tuple[str, ...]]:
        normalized = value.split("#", 1)[0]
        validated_urls.append(normalized)
        return normalized, ("93.184.216.34",)

    monkeypatch.setattr(crawler_module, "validate_url_and_resolve", fake_validate)

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt" or request.url.path == "/sitemap.xml":
            return httpx.Response(404, request=request)
        if request.url.path == "/":
            return httpx.Response(301, headers={"location": "/home"}, request=request)
        return httpx.Response(200, headers={"content-type": "text/html"}, text=HOME, request=request)

    result = Crawler(max_pages=1, max_depth=0, rate_limit_ms=0, transport=httpx.MockTransport(handler)).crawl("https://example.com/")
    assert len(result.pages) == 1
    assert result.pages[0].redirect_chain == ["https://example.com/home"]
    assert result.pages[0].final_url == "https://example.com/home"
    assert "https://example.com/home" in validated_urls


def test_rejects_external_redirects(monkeypatch) -> None:
    monkeypatch.setattr(
        crawler_module,
        "validate_url_and_resolve",
        lambda value: (value.split("#", 1)[0], ("93.184.216.34",)),
    )

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt" or request.url.path == "/sitemap.xml":
            return httpx.Response(404, request=request)
        return httpx.Response(302, headers={"location": "https://attacker.example/"}, request=request)

    result = Crawler(rate_limit_ms=0, transport=httpx.MockTransport(handler)).crawl("https://example.com/")
    assert result.crawled_count == 0
    assert any("Cross-site redirects" in item.message for item in result.errors)


def test_reads_sitemap_and_adds_discovered_pages(monkeypatch) -> None:
    monkeypatch.setattr(
        crawler_module,
        "validate_url_and_resolve",
        lambda value: (value.split("#", 1)[0], ("93.184.216.34",)),
    )

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nSitemap: https://example.com/sitemap.xml", request=request)
        if request.url.path == "/sitemap.xml":
            return httpx.Response(200, headers={"content-type": "application/xml"}, text="""<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.com/about</loc></url></urlset>""", request=request)
        if request.url.path == "/":
            return httpx.Response(200, headers={"content-type": "text/html"}, text=HOME, request=request)
        return httpx.Response(200, headers={"content-type": "text/html"}, text=ABOUT, request=request)

    result = Crawler(max_pages=2, max_depth=0, rate_limit_ms=0, transport=httpx.MockTransport(handler)).crawl("https://example.com/")
    assert "https://example.com/sitemap.xml" in result.sitemap_urls
    assert {page.url for page in result.pages} == {"https://example.com/", "https://example.com/about"}


def test_frontier_limit_skips_excess_sitemap_urls(monkeypatch) -> None:
    monkeypatch.setattr(
        crawler_module,
        "validate_url_and_resolve",
        lambda value: (value.split("#", 1)[0], ("93.184.216.34",)),
    )

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(
                200,
                text="User-agent: *\nAllow: /\nSitemap: https://example.com/sitemap.xml",
                request=request,
            )
        if request.url.path == "/sitemap.xml":
            xml = (
                "<urlset>"
                "<url><loc>https://example.com/about</loc></url>"
                "<url><loc>https://example.com/contact</loc></url>"
                "<url><loc>https://example.com/extra</loc></url>"
                "</urlset>"
            )
            return httpx.Response(200, headers={"content-type": "application/xml"}, text=xml, request=request)
        return httpx.Response(200, headers={"content-type": "text/html"}, text=HOME, request=request)

    result = Crawler(
        max_pages=10,
        max_depth=0,
        max_queued_urls=2,
        rate_limit_ms=0,
        transport=httpx.MockTransport(handler),
    ).crawl("https://example.com/")

    assert {page.url for page in result.pages} == {
        "https://example.com/",
        "https://example.com/about",
    }
    assert result.skipped_count == 1
    assert any("more than 2 same-site locations" in item.message for item in result.errors)


def test_duplicate_sitemap_urls_do_not_consume_frontier_capacity(monkeypatch) -> None:
    monkeypatch.setattr(
        crawler_module,
        "validate_url_and_resolve",
        lambda value: (value.split("#", 1)[0], ("93.184.216.34",)),
    )

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(
                200,
                text="User-agent: *\nAllow: /\nSitemap: https://example.com/sitemap.xml",
                request=request,
            )
        if request.url.path == "/sitemap.xml":
            xml = (
                "<urlset>"
                "<url><loc>https://example.com/about</loc></url>"
                "<url><loc>https://example.com/about</loc></url>"
                "<url><loc>https://example.com/about</loc></url>"
                "<url><loc>https://example.com/about</loc></url>"
                "<url><loc>https://example.com/contact</loc></url>"
                "<url><loc>https://example.com/faq</loc></url>"
                "<url><loc>https://example.com/extra</loc></url>"
                "</urlset>"
            )
            return httpx.Response(200, headers={"content-type": "application/xml"}, text=xml, request=request)
        return httpx.Response(200, headers={"content-type": "text/html"}, text=HOME, request=request)

    result = Crawler(
        max_pages=10,
        max_depth=0,
        max_queued_urls=4,
        rate_limit_ms=0,
        transport=httpx.MockTransport(handler),
    ).crawl("https://example.com/")

    assert len(result.pages) == 4
    assert {page.url for page in result.pages} == {
        "https://example.com/",
        "https://example.com/about",
        "https://example.com/contact",
        "https://example.com/faq",
    }
    assert result.skipped_count == 1


def test_crawler_validates_max_queued_urls() -> None:
    with pytest.raises(ValueError, match="max_queued_urls"):
        Crawler(max_queued_urls=0)
    with pytest.raises(ValueError, match="max_queued_urls"):
        Crawler(max_queued_urls=100_001)


def test_sitemap_dtd_is_rejected(monkeypatch) -> None:
    monkeypatch.setattr(
        crawler_module,
        "validate_url_and_resolve",
        lambda value: (value.split("#", 1)[0], ("93.184.216.34",)),
    )

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(404, request=request)
        if request.url.path == "/sitemap.xml":
            return httpx.Response(200, headers={"content-type": "application/xml"}, text='<!DOCTYPE urlset [<!ENTITY x "boom">]><urlset/>', request=request)
        return httpx.Response(200, headers={"content-type": "text/html"}, text=HOME, request=request)

    result = Crawler(max_pages=1, max_depth=0, rate_limit_ms=0, transport=httpx.MockTransport(handler)).crawl("https://example.com/")
    assert any("DTD and entity" in item.message for item in result.errors)


def test_network_failure_is_returned_as_crawl_error(monkeypatch) -> None:
    monkeypatch.setattr(
        crawler_module,
        "validate_url_and_resolve",
        lambda value: (value.split("#", 1)[0], ("93.184.216.34",)),
    )

    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("network unavailable", request=request)

    result = Crawler(rate_limit_ms=0, transport=httpx.MockTransport(handler)).crawl("https://example.com/")
    assert result.crawled_count == 0
    assert result.errors
    assert "Could not read robots.txt" in result.errors[0].message


def test_pauses_when_robots_file_exceeds_safety_limit(monkeypatch) -> None:
    monkeypatch.setattr(
        crawler_module,
        "validate_url_and_resolve",
        lambda value: (value.split("#", 1)[0], ("93.184.216.34",)),
    )
    requests: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request.url.path)
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /\n" + ("# padding\n" * 40_000), request=request)
        return httpx.Response(200, headers={"content-type": "text/html"}, text=HOME, request=request)

    result = Crawler(rate_limit_ms=0, transport=httpx.MockTransport(handler)).crawl("https://example.com/")
    assert result.crawled_count == 0
    assert requests == ["/robots.txt"]
    assert "exceeded" in result.errors[0].message


def test_rejects_dtd_even_when_it_appears_after_initial_xml_bytes(monkeypatch) -> None:
    monkeypatch.setattr(
        crawler_module,
        "validate_url_and_resolve",
        lambda value: (value.split("#", 1)[0], ("93.184.216.34",)),
    )

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(404, request=request)
        if request.url.path == "/sitemap.xml":
            xml = "<?xml version='1.0'?>" + (" " * 5000) + '<!DOCTYPE urlset [<!ENTITY x "boom">]><urlset/>'
            return httpx.Response(200, headers={"content-type": "application/xml"}, text=xml, request=request)
        return httpx.Response(200, headers={"content-type": "text/html"}, text=HOME, request=request)

    result = Crawler(max_pages=1, max_depth=0, rate_limit_ms=0, transport=httpx.MockTransport(handler)).crawl("https://example.com/")
    assert any("DTD and entity" in item.message for item in result.errors)
