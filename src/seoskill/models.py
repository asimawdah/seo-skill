"""Typed observation models shared by the internal crawler and analyzers."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from typing import Any, Literal

Severity = Literal["critical", "high", "medium", "low", "info"]


@dataclass(slots=True)
class Finding:
    code: str
    title: str
    severity: Severity
    category: str
    url: str | None
    description: str
    evidence: str
    recommendation: str
    impact: int = 3
    effort: int = 2
    confidence: float = 0.9

    @property
    def priority_score(self) -> float:
        """A transparent internal triage value; never presented as a ranking score."""
        severity_weight = {"critical": 5, "high": 4, "medium": 3, "low": 2, "info": 1}
        return round(severity_weight[self.severity] * self.impact * self.confidence / max(self.effort, 1), 2)

    def to_dict(self) -> dict[str, Any]:
        """Serialize an internal observation without exposing prioritization math."""
        return asdict(self)


@dataclass(slots=True)
class PageData:
    url: str
    status_code: int
    content_type: str
    elapsed_ms: int
    bytes_downloaded: int
    final_url: str | None = None
    title: str | None = None
    description: str | None = None
    canonical: str | None = None
    h1: list[str] = field(default_factory=list)
    headings: dict[str, list[str]] = field(default_factory=dict)
    images: list[dict[str, str | None]] = field(default_factory=list)
    links: list[dict[str, str | None]] = field(default_factory=list)
    meta_robots: str | None = None
    x_robots_tag: str | None = None
    html_lang: str | None = None
    viewport: str | None = None
    open_graph: dict[str, str] = field(default_factory=dict)
    schema_types: list[str] = field(default_factory=list)
    schema_errors: int = 0
    word_count: int = 0
    truncated: bool = False
    redirect_chain: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class CrawlError:
    url: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


@dataclass(slots=True)
class CrawlResult:
    target_url: str
    final_url: str
    started_at: str
    duration_ms: int
    max_pages: int
    max_depth: int
    pages: list[PageData] = field(default_factory=list)
    errors: list[CrawlError] = field(default_factory=list)
    sitemap_urls: list[str] = field(default_factory=list)
    robots_status: int | None = None
    skipped_count: int = 0

    @property
    def crawled_count(self) -> int:
        return len(self.pages)

    def to_dict(self, findings: list[Finding] | None = None) -> dict[str, Any]:
        return {
            "schema_version": "1.0",
            "tool": {"name": "seo-skill", "version": "0.1.0"},
            "target_url": self.target_url,
            "final_url": self.final_url,
            "started_at": self.started_at,
            "duration_ms": self.duration_ms,
            "limits": {"max_pages": self.max_pages, "max_depth": self.max_depth},
            "summary": {
                "pages_crawled": self.crawled_count,
                "errors": len(self.errors),
                "skipped": self.skipped_count,
                "findings": len(findings or []),
            },
            "robots": {"status_code": self.robots_status},
            "sitemaps": self.sitemap_urls,
            "pages": [page.to_dict() for page in self.pages],
            "errors": [error.to_dict() for error in self.errors],
            "findings": [finding.to_dict() for finding in (findings or [])],
            "generated_at": datetime.now(UTC).isoformat(),
        }
