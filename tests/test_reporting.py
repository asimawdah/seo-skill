import json

from seoskill.models import CrawlResult, Finding
from seoskill.reporting import health_score, to_json, to_markdown


def test_reports_are_portable_and_markdown_discloses_score_limitations() -> None:
    result = CrawlResult(
        target_url="https://example.com",
        final_url="https://example.com",
        started_at="2026-12-01T00:00:00+00:00",
        duration_ms=42,
        max_pages=20,
        max_depth=2,
    )
    finding = Finding("page.title_missing", "Missing page title", "high", "on-page", "https://example.com", "Missing", "No title", "Add one")
    parsed = json.loads(to_json(result, [finding]))
    assert parsed["schema_version"] == "1.0"
    assert parsed["findings"][0]["code"] == "page.title_missing"
    markdown = to_markdown(result, [finding])
    assert "not a search-engine score" in markdown
    assert 0 <= health_score([finding]) <= 100
