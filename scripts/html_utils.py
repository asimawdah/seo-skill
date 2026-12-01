"""Shared static HTML extraction helpers for SEO validation scripts."""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path


class SEOHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title_parts: list[str] = []
        self.description: str | None = None
        self.canonical: list[str] = []
        self.hreflang: list[tuple[str, str]] = []
        self.robots: list[str] = []
        self.lang: str | None = None
        self.h1: list[str] = []
        self.ids: set[str] = set()
        self.links: list[str] = []
        self.jsonld: list[str] = []
        self._in_title = False
        self._heading: str | None = None
        self._heading_parts: list[str] = []
        self._jsonld_parts: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): value for key, value in attrs}
        tag = tag.lower()
        if tag == "html":
            self.lang = values.get("lang")
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            name = (values.get("name") or "").lower()
            content = (values.get("content") or "").strip()
            if name == "description":
                self.description = content or None
            elif name in {"robots", "googlebot"} and content:
                self.robots.append(content)
        elif tag == "link":
            rel = (values.get("rel") or "").lower().split()
            href = values.get("href")
            hreflang = (values.get("hreflang") or "").strip()
            if "canonical" in rel and href:
                self.canonical.append(href.strip())
            if "alternate" in rel and hreflang and href:
                self.hreflang.append((hreflang, href.strip()))
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._heading = tag
            self._heading_parts = []
        elif tag == "a":
            href = values.get("href")
            if href:
                self.links.append(href.strip())
        element_id = values.get("id")
        if element_id:
            self.ids.add(element_id)
        if tag == "script" and (values.get("type") or "").lower().split(";")[0].strip() == "application/ld+json":
            self._jsonld_parts = []

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title":
            self._in_title = False
        if self._heading == tag and self._heading is not None:
            text = " ".join(" ".join(self._heading_parts).split())
            if tag == "h1" and text:
                self.h1.append(text)
            self._heading = None
            self._heading_parts = []
        if tag == "script" and self._jsonld_parts is not None:
            self.jsonld.append("".join(self._jsonld_parts).strip())
            self._jsonld_parts = None

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)
        if self._heading is not None:
            self._heading_parts.append(data)
        if self._jsonld_parts is not None:
            self._jsonld_parts.append(data)

    @property
    def title(self) -> str | None:
        value = " ".join(" ".join(self.title_parts).split()).strip()
        return value or None


def read_html(path: Path) -> tuple[SEOHTMLParser, str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    parser = SEOHTMLParser()
    parser.feed(text)
    parser.close()
    return parser, text
