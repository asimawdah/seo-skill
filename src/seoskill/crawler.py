"""Polite, bounded same-site crawler with explicit redirect and robots handling."""

from __future__ import annotations

import time
import xml.etree.ElementTree as ET
from collections import deque
from dataclasses import dataclass
from datetime import UTC, datetime
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

import httpx

from seoskill.html_parser import parse_html
from seoskill.models import CrawlError, CrawlResult, PageData
from seoskill.safety import UnsafeURLError, validate_url_and_resolve
from seoskill.transport import PinnedHTTPTransport

USER_AGENT = "SEO-SkillBot/0.1 (+https://github.com/asimawdah/seo-skill)"
REDIRECT_CODES = {301, 302, 303, 307, 308}


@dataclass(slots=True)
class _FetchResult:
    status_code: int
    headers: httpx.Headers
    url: str
    body: bytes
    elapsed_ms: int
    truncated: bool
    redirects: list[str]


class Crawler:
    def __init__(
        self,
        *,
        max_pages: int = 100,
        max_queued_urls: int = 10_000,
        max_depth: int = 3,
        timeout: float = 15.0,
        max_bytes: int = 2_000_000,
        rate_limit_ms: int = 150,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        if not 1 <= max_pages <= 10_000:
            raise ValueError("max_pages must be between 1 and 10000")
        if not 1 <= max_queued_urls <= 100_000:
            raise ValueError("max_queued_urls must be between 1 and 100000")
        if not 0 <= max_depth <= 20:
            raise ValueError("max_depth must be between 0 and 20")
        if not 1 <= timeout <= 120:
            raise ValueError("timeout must be between 1 and 120 seconds")
        if not 16_384 <= max_bytes <= 20_000_000:
            raise ValueError("max_bytes must be between 16384 and 20000000")
        if not 0 <= rate_limit_ms <= 10_000:
            raise ValueError("rate_limit_ms must be between 0 and 10000")
        self.max_pages = max_pages
        self.max_queued_urls = max_queued_urls
        self.max_depth = max_depth
        self.timeout = timeout
        self.max_bytes = max_bytes
        self.rate_limit_ms = rate_limit_ms
        # A caller-supplied transport is trusted; the built-in default below
        # is the only transport that guarantees DNS-pinned connections.
        self._transport = transport
        self._last_request = 0.0
        self._root_host = ""
        self._root_port: int | None = None
        self._robots = RobotFileParser()
        self._robots_delay = 0.0
        self._client: httpx.Client | None = None
        self._active_transport: PinnedHTTPTransport | None = None

    def crawl(self, target_url: str) -> CrawlResult:
        started = time.monotonic()
        started_at = datetime.now(UTC).isoformat()
        normalized, _ = validate_url_and_resolve(target_url)
        parts = urlsplit(normalized)
        self._root_host = (parts.hostname or "").lower()
        self._root_port = parts.port
        pages: list[PageData] = []
        errors: list[CrawlError] = []
        sitemap_urls: list[str] = []
        skipped = 0
        robots_status: int | None = None
        robots_text = ""
        final_url = normalized

        active_transport = (
            self._transport if self._transport is not None else PinnedHTTPTransport()
        )
        self._active_transport = (
            active_transport if isinstance(active_transport, PinnedHTTPTransport) else None
        )
        with httpx.Client(
            timeout=httpx.Timeout(self.timeout),
            follow_redirects=False,
            headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"},
            limits=httpx.Limits(max_connections=4, max_keepalive_connections=2),
            trust_env=False,
            transport=active_transport,
        ) as client:
            self._client = client
            robots_url = urljoin(normalized, "/robots.txt")
            try:
                robots_response = self._fetch(robots_url, max_redirects=3, max_bytes=256_000)
                robots_status = robots_response.status_code
                if robots_response.truncated:
                    raise ValueError("robots.txt exceeded the 256 KB safety limit")
                self._robots.set_url(robots_response.url)
                if 200 <= robots_status < 300:
                    robots_text = robots_response.body.decode("utf-8", errors="replace")
                    self._robots.parse(robots_text.splitlines())
                    self._robots_delay = float(self._robots.crawl_delay(USER_AGENT) or 0)
                elif robots_status in {404, 410}:
                    self._robots.parse([])
                else:
                    # A temporary robots failure is treated conservatively.
                    self._robots.parse(["User-agent: *", "Disallow: /"])
                    errors.append(CrawlError(robots_url, f"robots.txt returned HTTP {robots_status}; crawling paused by policy"))
            except (httpx.HTTPError, UnsafeURLError, ValueError) as exc:
                self._robots.parse(["User-agent: *", "Disallow: /"])
                errors.append(CrawlError(robots_url, f"Could not read robots.txt; crawling paused by policy: {exc}"))

            if not self._robots.can_fetch(USER_AGENT, normalized):
                errors.append(CrawlError(normalized, "The target URL is disallowed by robots.txt"))
                return self._result(normalized, final_url, started_at, started, pages, errors, sitemap_urls, robots_status, skipped)

            try:
                sitemap_urls = self._discover_sitemaps(normalized, robots_text)
            except (httpx.HTTPError, UnsafeURLError, ValueError, ET.ParseError) as exc:
                errors.append(CrawlError(normalized, f"Sitemap discovery failed: {exc}"))

            queue: deque[tuple[str, int]] = deque()
            queued: set[str] = set()
            visited: set[str] = set()

            def enqueue(candidate: str, depth: int) -> None:
                nonlocal skipped
                normalized_candidate = _normalize_crawl_url(candidate)
                if normalized_candidate in visited or normalized_candidate in queued:
                    return
                if len(queued) >= self.max_queued_urls:
                    skipped += 1
                    return
                queue.append((normalized_candidate, depth))
                queued.add(normalized_candidate)

            enqueue(normalized, 0)
            for sitemap_url in sitemap_urls:
                for discovered in self._read_sitemap(
                    sitemap_url, errors, max_urls=self.max_queued_urls
                ):
                    if self._same_site(discovered):
                        enqueue(discovered, 1)

            while queue and len(pages) < self.max_pages:
                current, depth = queue.popleft()
                queued.discard(current)
                if current in visited:
                    continue
                visited.add(current)
                if not self._same_site(current) or not self._robots.can_fetch(USER_AGENT, current):
                    skipped += 1
                    continue
                try:
                    fetched = self._fetch(current, max_redirects=5, max_bytes=self.max_bytes)
                except (httpx.HTTPError, UnsafeURLError, ValueError) as exc:
                    errors.append(CrawlError(current, str(exc)))
                    continue

                final_url = fetched.url if current == normalized else final_url
                content_type = fetched.headers.get("content-type", "").split(";", 1)[0].strip().lower()
                is_html = content_type in {"text/html", "application/xhtml+xml"}
                page = PageData(
                    url=current,
                    status_code=fetched.status_code,
                    final_url=fetched.url,
                    content_type=content_type,
                    elapsed_ms=fetched.elapsed_ms,
                    bytes_downloaded=len(fetched.body),
                    truncated=fetched.truncated,
                    redirect_chain=fetched.redirects,
                )
                if is_html and fetched.body:
                    encoding = "utf-8"
                    raw_body = fetched.body  # httpx.iter_bytes() already decodes content-encoding.
                    try:
                        page_encoding = fetched.headers.get("content-type", "")
                        if "charset=" in page_encoding:
                            encoding = page_encoding.split("charset=", 1)[1].split(";", 1)[0].strip(" '\"")
                        html = raw_body.decode(encoding, errors="replace")
                    except LookupError:
                        html = raw_body.decode("utf-8", errors="replace")
                    parsed = parse_html(html)
                    page.title = parsed.title
                    page.description = parsed.description
                    page.canonical = parsed.canonical
                    page.h1 = parsed.h1
                    page.headings = parsed.headings
                    page.images = parsed.images
                    page.links = parsed.links
                    page.meta_robots = parsed.meta_robots
                    page.x_robots_tag = fetched.headers.get("x-robots-tag")
                    page.html_lang = parsed.html_lang
                    page.viewport = parsed.viewport
                    page.open_graph = parsed.open_graph
                    page.schema_types = parsed.schema_types
                    page.schema_errors = parsed.schema_errors
                    page.word_count = parsed.word_count
                    if depth < self.max_depth and fetched.status_code < 400:
                        for link in page.links:
                            href = link.get("href")
                            if not href:
                                continue
                            absolute = _normalize_crawl_url(urljoin(fetched.url, href))
                            if self._same_site(absolute):
                                enqueue(absolute, depth + 1)
                pages.append(page)
            if queue:
                skipped += len(queue)
            self._client = None
            self._active_transport = None

        return self._result(normalized, final_url, started_at, started, pages, errors, sitemap_urls, robots_status, skipped)

    def _fetch(self, url: str, *, max_redirects: int, max_bytes: int) -> _FetchResult:
        if self._client is None:
            raise RuntimeError("Crawler client is not initialized")
        current, addresses = validate_url_and_resolve(url)
        redirects: list[str] = []
        for redirect_count in range(max_redirects + 1):
            if not self._same_site(current):
                raise UnsafeURLError("Cross-site redirects are not followed")
            if self._active_transport is not None:
                self._active_transport.pin_url(current, addresses)
            self._wait_before_request()
            started = time.monotonic()
            with self._client.stream("GET", current) as response:
                body = bytearray()
                truncated = False
                declared_length = response.headers.get("content-length")
                if declared_length and declared_length.isdigit() and int(declared_length) > max_bytes:
                    truncated = True
                for chunk in response.iter_bytes():
                    remaining = max_bytes - len(body)
                    if remaining <= 0:
                        truncated = True
                        break
                    body.extend(chunk[:remaining])
                    if len(chunk) > remaining:
                        truncated = True
                        break
                elapsed_ms = round((time.monotonic() - started) * 1000)
                status = response.status_code
                headers = response.headers
                response_url = str(response.url)
                location = headers.get("location")
            if status not in REDIRECT_CODES or not location:
                return _FetchResult(status, headers, response_url, bytes(body), elapsed_ms, truncated, redirects)
            if redirect_count >= max_redirects:
                raise ValueError(f"Exceeded {max_redirects} redirects")
            next_url, next_addresses = validate_url_and_resolve(urljoin(current, location))
            if not self._same_site(next_url):
                raise UnsafeURLError("Cross-site redirects are not followed")
            redirects.append(next_url)
            current = next_url
            addresses = next_addresses
        raise ValueError("Redirect handling failed")

    def _discover_sitemaps(self, base_url: str, robots_text: str) -> list[str]:
        # Reuse the already-fetched robots.txt body; do not make a duplicate request.
        sitemap_locations: list[str] = []
        for line in robots_text.splitlines():
            key, separator, value = line.partition(":")
            if separator and key.strip().lower() == "sitemap":
                candidate = urljoin(base_url, value.strip())
                if self._same_site(candidate):
                    sitemap_locations.append(candidate)
        default_sitemap = urljoin(base_url, "/sitemap.xml")
        if default_sitemap not in sitemap_locations:
            sitemap_locations.append(default_sitemap)
        discovered: list[str] = []
        for sitemap in sitemap_locations[:5]:
            if sitemap not in discovered and self._sitemap_exists(sitemap):
                discovered.append(sitemap)
        return discovered

    def _sitemap_exists(self, url: str) -> bool:
        try:
            response = self._fetch(url, max_redirects=3, max_bytes=1_000_000)
            return 200 <= response.status_code < 300 and (
                "xml" in response.headers.get("content-type", "") or response.body.lstrip().startswith(b"<")
            )
        except (httpx.HTTPError, UnsafeURLError, ValueError):
            return False

    def _read_sitemap(
        self, sitemap_url: str, errors: list[CrawlError],
        visited: set[str] | None = None, depth: int = 0,
        max_urls: int = 10_000,
    ) -> list[str]:
        visited = visited if visited is not None else set()
        if sitemap_url in visited or depth > 2 or len(visited) >= 20:
            return []
        visited.add(sitemap_url)
        try:
            response = self._fetch(sitemap_url, max_redirects=3, max_bytes=1_000_000)
            if not 200 <= response.status_code < 300:
                errors.append(CrawlError(sitemap_url, f"Sitemap returned HTTP {response.status_code}"))
                return []
            raw = response.body
            if response.truncated:
                raise ValueError("Sitemap exceeded the 1 MB safety limit")
            # The response is bounded to 1 MB, so inspect the entire document for DTDs.
            upper_sample = raw.upper()
            if b"<!DOCTYPE" in upper_sample or b"<!ENTITY" in upper_sample:
                raise ValueError("DTD and entity declarations are not accepted in sitemaps")
            root = ET.fromstring(raw)
            locations: list[str] = []
            seen_locations: set[str] = set()
            is_index = root.tag.rsplit("}", 1)[-1] == "sitemapindex"
            location_limit = 5 if is_index else max_urls
            for element in root.iter():
                if element.tag.rsplit("}", 1)[-1] == "loc" and element.text:
                    candidate = _normalize_crawl_url(urljoin(sitemap_url, element.text.strip()))
                    if self._same_site(candidate):
                        if candidate in seen_locations:
                            continue
                        if len(locations) >= location_limit:
                            errors.append(
                                CrawlError(
                                    sitemap_url,
                                    f"Sitemap contains more than {location_limit} unique same-site locations; additional entries were ignored",
                                )
                            )
                            break
                        seen_locations.add(candidate)
                        locations.append(candidate)
            if is_index:
                pages: list[str] = []
                for child_sitemap in locations:
                    remaining = max_urls - len(pages)
                    if remaining <= 0:
                        break
                    pages.extend(
                        self._read_sitemap(
                            child_sitemap, errors, visited, depth + 1, max_urls=remaining
                        )
                    )
                return pages
            return locations
        except (httpx.HTTPError, UnsafeURLError, ValueError, ET.ParseError) as exc:
            errors.append(CrawlError(sitemap_url, f"Could not parse sitemap: {exc}"))
            return []

    def _same_site(self, url: str) -> bool:
        try:
            parts = urlsplit(url)
            host = (parts.hostname or "").lower()
            port = parts.port
            if not self._root_host or host != self._root_host:
                return False
            expected_port = self._root_port
            if expected_port is None:
                if port not in {None, 80, 443}:
                    return False
            elif port != expected_port:
                return False
            return parts.scheme in {"http", "https"}
        except ValueError:
            return False

    def _wait_before_request(self) -> None:
        delay = max(self.rate_limit_ms / 1000, self._robots_delay)
        remaining = delay - (time.monotonic() - self._last_request)
        if remaining > 0:
            time.sleep(remaining)
        self._last_request = time.monotonic()

    def _result(
        self,
        target_url: str,
        final_url: str,
        started_at: str,
        started: float,
        pages: list[PageData],
        errors: list[CrawlError],
        sitemap_urls: list[str],
        robots_status: int | None,
        skipped: int,
    ) -> CrawlResult:
        return CrawlResult(
            target_url=target_url,
            final_url=final_url,
            started_at=started_at,
            duration_ms=round((time.monotonic() - started) * 1000),
            max_pages=self.max_pages,
            max_depth=self.max_depth,
            pages=pages,
            errors=errors,
            sitemap_urls=sitemap_urls,
            robots_status=robots_status,
            skipped_count=skipped,
        )


def _normalize_crawl_url(url: str) -> str:
    parts = urlsplit(url)
    path = parts.path or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, parts.query, ""))
