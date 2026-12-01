import json
import runpy
import sys

import pytest

import seoskill.cli as cli_module
from seoskill.models import CrawlResult, PageData
from seoskill.safety import UnsafeURLError


def sample_result(pages: bool = True) -> CrawlResult:
    result = CrawlResult(
        target_url="https://example.com",
        final_url="https://example.com",
        started_at="2026-12-01T00:00:00+00:00",
        duration_ms=10,
        max_pages=10,
        max_depth=1,
        robots_status=404,
    )
    if pages:
        result.pages.append(PageData("https://example.com", 200, "text/html", 10, 120))
    return result


class FakeCrawler:
    def __init__(self, result: CrawlResult | None = None, error: Exception | None = None) -> None:
        self.result = result or sample_result()
        self.error = error

    def crawl(self, url: str) -> CrawlResult:
        if self.error:
            raise self.error
        return self.result


def test_cli_writes_json_report_to_stdout(monkeypatch, capsys) -> None:
    monkeypatch.setattr(cli_module, "Crawler", lambda **kwargs: FakeCrawler())
    code = cli_module.main(["audit", "https://example.com", "--format", "json"])
    output = capsys.readouterr()
    assert code == 0
    assert json.loads(output.out)["summary"]["pages_crawled"] == 1
    assert "Completed:" in output.err


def test_cli_writes_markdown_report_to_file(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(cli_module, "Crawler", lambda **kwargs: FakeCrawler())
    output = tmp_path / "reports" / "audit.md"
    code = cli_module.main(["audit", "https://example.com", "--output", str(output)])
    assert code == 0
    assert "SEO Skill audit report" in output.read_text(encoding="utf-8")


def test_cli_returns_nonzero_for_no_pages(monkeypatch) -> None:
    monkeypatch.setattr(cli_module, "Crawler", lambda **kwargs: FakeCrawler(sample_result(pages=False)))
    assert cli_module.main(["audit", "https://example.com"]) == 1


def test_cli_handles_fatal_input_and_network_errors(monkeypatch) -> None:
    monkeypatch.setattr(cli_module, "Crawler", lambda **kwargs: FakeCrawler(error=UnsafeURLError("blocked")))
    assert cli_module.main(["audit", "http://localhost"]) == 2


def test_cli_rejects_invalid_limits() -> None:
    with pytest.raises(SystemExit) as error:
        cli_module.main(["audit", "https://example.com", "--max-pages", "0"])
    assert error.value.code == 2


def test_module_entrypoint_supports_version(monkeypatch, capsys) -> None:
    monkeypatch.setattr(sys, "argv", ["seo-skill", "--version"])
    with pytest.raises(SystemExit) as error:
        runpy.run_module("seoskill.__main__", run_name="__main__")
    assert error.value.code == 0
    assert "seo-skill 0.1.0" in capsys.readouterr().out
