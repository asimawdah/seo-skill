"""Small, dependency-free HTML metadata extractor for deterministic audits."""

from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from typing import Any


class SEOHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title: str | None = None
        self.description: str | None = None
        self.canonical: str | None = None
        self.meta_robots: str | None = None
        self.html_lang: str | None = None
        self.viewport: str | None = None
        self.open_graph: dict[str, str] = {}
        self.h1: list[str] = []
        self.headings: dict[str, list[str]] = {f"h{i}": [] for i in range(1, 7)}
        self.images: list[dict[str, str | None]] = []
        self.links: list[dict[str, str | None]] = []
        self.schema_types: list[str] = []
        self.schema_errors = 0
        self._title_depth = 0
        self._heading: str | None = None
        self._heading_parts: list[str] = []
        self._text_parts: list[str] = []
        self._jsonld_depth = 0
        self._jsonld_parts: list[str] = []
        self._anchor_depth = 0
        self._anchor_index: int | None = None
        self._anchor_parts: list[str] = []
        self._excluded_text_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key.lower(): value for key, value in attrs}
        tag = tag.lower()
        if tag in {"script", "style", "template", "noscript"}:
            self._excluded_text_depth += 1
        if tag == "html":
            self.html_lang = values.get("lang")
        elif tag == "meta":
            name = (values.get("name") or "").strip().lower()
            prop = (values.get("property") or "").strip().lower()
            content = (values.get("content") or "").strip()
            if name == "description":
                self.description = content or None
            elif name in {"robots", "googlebot"}:
                self.meta_robots = content
            elif name == "viewport":
                self.viewport = content
            elif prop.startswith("og:") and content:
                self.open_graph[prop] = content
        elif tag == "link":
            rel = (values.get("rel") or "").lower().split()
            if "canonical" in rel:
                self.canonical = values.get("href")
        elif tag == "title":
            self._title_depth += 1
        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._heading = tag
            self._heading_parts = []
        elif tag == "img":
            self.images.append({"src": values.get("src"), "alt": values.get("alt")})
        elif tag == "a":
            self.links.append({"href": values.get("href"), "text": None})
            self._anchor_index = len(self.links) - 1
            self._anchor_parts = []
            self._anchor_depth += 1
        elif tag == "script" and (values.get("type") or "").lower() == "application/ld+json":
            self._jsonld_depth += 1
            self._jsonld_parts = []

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in {"script", "style", "template", "noscript"} and self._excluded_text_depth:
            self._excluded_text_depth -= 1
        if tag == "title" and self._title_depth:
            self._title_depth -= 1
        elif tag == self._heading and self._heading is not None:
            text = _clean_text(" ".join(self._heading_parts))
            if text:
                self.headings[self._heading].append(text)
                if self._heading == "h1":
                    self.h1.append(text)
            self._heading = None
            self._heading_parts = []
        elif tag == "a" and self._anchor_depth:
            if self._anchor_index is not None:
                self.links[self._anchor_index]["text"] = _clean_text(" ".join(self._anchor_parts)) or None
            self._anchor_depth -= 1
            self._anchor_index = None
            self._anchor_parts = []
        elif tag == "script" and self._jsonld_depth:
            raw = "".join(self._jsonld_parts).strip()
            if raw:
                try:
                    self._collect_schema_types(json.loads(raw))
                except (json.JSONDecodeError, TypeError):
                    self.schema_errors += 1
            self._jsonld_depth = 0
            self._jsonld_parts = []

    def handle_data(self, data: str) -> None:
        if self._title_depth:
            self.title = ((self.title or "") + " " + data).strip()
        if self._heading is not None:
            self._heading_parts.append(data)
        if self._jsonld_depth:
            self._jsonld_parts.append(data)
        if self._anchor_depth:
            self._anchor_parts.append(data)
        if not self._excluded_text_depth:
            self._text_parts.append(data)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    @property
    def word_count(self) -> int:
        return len(re.findall(r"\b\w+\b", _clean_text(" ".join(self._text_parts))))

    def _collect_schema_types(self, data: Any) -> None:
        if isinstance(data, list):
            for item in data:
                self._collect_schema_types(item)
        elif isinstance(data, dict):
            value = data.get("@type")
            if isinstance(value, str):
                self.schema_types.append(value)
            elif isinstance(value, list):
                self.schema_types.extend(str(item) for item in value if isinstance(item, str))
            graph = data.get("@graph")
            if graph is not None:
                self._collect_schema_types(graph)


def _clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def parse_html(html: str) -> SEOHTMLParser:
    parser = SEOHTMLParser()
    parser.feed(html)
    parser.close()
    # Link text is collected after parsing so nested text is included.
    return parser
