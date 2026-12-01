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


def test_cli_inspect_writes_machine_readable_observations(monkeypatch, capsys) -> None:
    monkeypatch.setattr(cli_module, "Crawler", lambda **kwargs: FakeCrawler())
    code = cli_module.main(["inspect", "https://example.com"])
    output = capsys.readouterr()
    assert code == 0
    parsed = json.loads(output.out)
    assert parsed["summary"]["pages_crawled"] == 1
    assert "findings" in parsed
    assert "Inspection complete:" in output.err
    assert "SEO Skill audit report" not in output.out
    assert "priority_score" not in output.out


def test_cli_returns_nonzero_for_no_pages(monkeypatch, capsys) -> None:
    monkeypatch.setattr(cli_module, "Crawler", lambda **kwargs: FakeCrawler(sample_result(pages=False)))
    assert cli_module.main(["inspect", "https://example.com"]) == 1
    assert json.loads(capsys.readouterr().out)["summary"]["pages_crawled"] == 0


def test_cli_handles_fatal_input_and_network_errors(monkeypatch) -> None:
    monkeypatch.setattr(cli_module, "Crawler", lambda **kwargs: FakeCrawler(error=UnsafeURLError("blocked")))
    assert cli_module.main(["inspect", "http://localhost"]) == 2


@pytest.mark.parametrize(
    ("option", "value"),
    [
        ("--max-pages", "0"),
        ("--max-queued-urls", "0"),
        ("--max-queued-urls", "100001"),
    ],
)
def test_cli_rejects_invalid_limits(option: str, value: str) -> None:
    with pytest.raises(SystemExit) as error:
        cli_module.main(["inspect", "https://example.com", option, value])
    assert error.value.code == 2


def test_cli_no_longer_offers_report_export() -> None:
    with pytest.raises(SystemExit) as error:
        cli_module.main(["inspect", "https://example.com", "--output", "audit.md"])
    assert error.value.code == 2


def test_module_entrypoint_supports_version(monkeypatch, capsys) -> None:
    monkeypatch.setattr(sys, "argv", ["seo-skill", "--version"])
    with pytest.raises(SystemExit) as error:
        runpy.run_module("seoskill.__main__", run_name="__main__")
    assert error.value.code == 0
    assert "seo-skill 0.1.0" in capsys.readouterr().out
