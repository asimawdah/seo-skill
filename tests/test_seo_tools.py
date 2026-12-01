from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def run_script(name: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_skill_validator_checks_all_manifests() -> None:
    result = run_script("validate_skill.py", "--all")
    assert result.returncode == 0, result.stderr
    assert "19 manifest(s)" in result.stdout


def test_metadata_validator_accepts_valid_built_page(tmp_path: Path) -> None:
    html = tmp_path / "index.html"
    html.write_text(
        '<html lang="en"><head><title>Home</title>'
        '<meta name="description" content="A real home page">'
        '<link rel="canonical" href="https://example.com/">'
        '</head><body><h1>Home</h1></body></html>',
        encoding="utf-8",
    )
    result = run_script("validate_metadata.py", str(tmp_path), "--base-url", "https://example.com")
    assert result.returncode == 0, result.stdout + result.stderr


def test_metadata_validator_detects_duplicate_titles(tmp_path: Path) -> None:
    for route in ("index.html", "about/index.html"):
        file = tmp_path / route
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(
            '<html lang="en"><head><title>Same title</title>'
            '<meta name="description" content="Unique description">'
            f'<link rel="canonical" href="https://example.com/{route.replace("index.html", "")}">'
            '</head><body><h1>Page</h1></body></html>',
            encoding="utf-8",
        )
    result = run_script("validate_metadata.py", str(tmp_path), "--base-url", "https://example.com")
    assert result.returncode == 1
    assert "duplicate title" in result.stdout


def test_jsonld_validator_accepts_valid_jsonld(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text(
        '<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization"}</script>',
        encoding="utf-8",
    )
    result = run_script("validate_jsonld.py", str(tmp_path))
    assert result.returncode == 0, result.stdout + result.stderr


def test_jsonld_validator_rejects_invalid_json(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text(
        '<script type="application/ld+json">{invalid}</script>',
        encoding="utf-8",
    )
    result = run_script("validate_jsonld.py", str(tmp_path))
    assert result.returncode == 1
    assert "invalid JSON" in result.stdout


def test_sitemap_validator_accepts_valid_urlset(tmp_path: Path) -> None:
    sitemap = tmp_path / "sitemap.xml"
    sitemap.write_text(
        '<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        '<url><loc>https://example.com/</loc><lastmod>2026-12-01</lastmod></url></urlset>',
        encoding="utf-8",
    )
    result = run_script("validate_sitemap.py", str(sitemap), "--base-url", "https://example.com")
    assert result.returncode == 0, result.stdout + result.stderr


def test_sitemap_validator_rejects_external_urls_and_bad_dates(tmp_path: Path) -> None:
    sitemap = tmp_path / "sitemap.xml"
    sitemap.write_text(
        '<urlset><url><loc>https://other.example/page</loc><lastmod>yesterday</lastmod></url></urlset>',
        encoding="utf-8",
    )
    result = run_script("validate_sitemap.py", str(sitemap), "--base-url", "https://example.com")
    assert result.returncode == 1
    assert "Cross-host" in result.stdout
    assert "Invalid lastmod" in result.stdout


def test_robots_validator_detects_wildcard_block(tmp_path: Path) -> None:
    robots = tmp_path / "robots.txt"
    robots.write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    blocked = run_script("validate_robots.py", str(robots), "--base-url", "https://example.com")
    allowed = run_script("validate_robots.py", str(robots), "--base-url", "https://example.com", "--allow-block-all")
    assert blocked.returncode == 1
    assert allowed.returncode == 0


def test_internal_link_checker_resolves_relative_and_fragment_links(tmp_path: Path) -> None:
    root = tmp_path / "dist"
    (root / "guide").mkdir(parents=True)
    (root / "index.html").write_text(
        '<a href="/guide/">Guide</a><a href="#home">Home</a><div id="home"></div>',
        encoding="utf-8",
    )
    (root / "guide" / "index.html").write_text(
        '<a href="../index.html#home">Home</a>',
        encoding="utf-8",
    )
    result = run_script("check_internal_links.py", str(root), "--base-url", "https://example.com")
    assert result.returncode == 0, result.stdout + result.stderr


def test_internal_link_checker_detects_missing_local_target(tmp_path: Path) -> None:
    root = tmp_path / "dist"
    root.mkdir()
    (root / "index.html").write_text('<a href="/missing">Missing page</a>', encoding="utf-8")
    result = run_script("check_internal_links.py", str(root), "--base-url", "https://example.com")
    assert result.returncode == 1
    assert "broken internal link" in result.stdout


def test_lighthouse_tool_documents_missing_dependency() -> None:
    result = run_script("run_lighthouse.py", "--help")
    assert result.returncode == 0
    assert "--fail-under" in result.stdout


def test_combined_preflight_runs_selected_validators(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text(
        '<html lang="en"><head><title>Home</title>'
        '<meta name="description" content="A real home page">'
        '<link rel="canonical" href="https://example.com/">'
        '</head><body><h1>Home</h1></body></html>',
        encoding="utf-8",
    )
    robots = tmp_path / "robots.txt"
    robots.write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    sitemap = tmp_path / "sitemap.xml"
    sitemap.write_text('<urlset><url><loc>https://example.com/</loc></url></urlset>', encoding="utf-8")
    result = run_script(
        "validate_site.py", str(tmp_path), "--base-url", "https://example.com",
        "--robots", str(robots), "--sitemap", str(sitemap),
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "6/6 checks passed" in result.stdout


def test_hreflang_validator_accepts_reciprocal_local_alternates(tmp_path: Path) -> None:
    root = tmp_path / "dist"
    (root / "ar").mkdir(parents=True)
    (root / "index.html").write_text(
        '<html lang="en"><head>'
        '<link rel="alternate" hreflang="en" href="https://example.com/">'
        '<link rel="alternate" hreflang="ar" href="https://example.com/ar/">'
        '</head><body>English</body></html>', encoding="utf-8",
    )
    (root / "ar" / "index.html").write_text(
        '<html lang="ar"><head>'
        '<link rel="alternate" hreflang="en" href="https://example.com/">'
        '<link rel="alternate" hreflang="ar" href="https://example.com/ar/">'
        '</head><body>العربية</body></html>', encoding="utf-8",
    )
    result = run_script("validate_hreflang.py", str(root), "--base-url", "https://example.com")
    assert result.returncode == 0, result.stdout + result.stderr


def test_hreflang_validator_detects_missing_reciprocal_link(tmp_path: Path) -> None:
    root = tmp_path / "dist"
    (root / "ar").mkdir(parents=True)
    (root / "index.html").write_text(
        '<link rel="alternate" hreflang="ar" href="https://example.com/ar/">', encoding="utf-8",
    )
    (root / "ar" / "index.html").write_text("<html lang='ar'></html>", encoding="utf-8")
    result = run_script("validate_hreflang.py", str(root), "--base-url", "https://example.com")
    assert result.returncode == 1
    assert "does not link back" in result.stdout

def test_search_console_cli_help() -> None:
    result = run_script("search_console.py", "--help")
    assert result.returncode == 0
    assert "Search Console" in result.stdout


def test_search_console_rejects_reversed_date_range_before_auth() -> None:
    result = run_script(
        "search_console.py", "--site", "sc-domain:example.com",
        "--start-date", "2026-12-02", "--end-date", "2026-12-01",
    )
    assert result.returncode == 2
    assert "cannot be after" in result.stderr


def test_pagespeed_insights_rejects_non_http_url() -> None:
    result = run_script("pagespeed_insights.py", "file:///etc/passwd")
    assert result.returncode == 2
    assert "absolute HTTP(S)" in result.stderr


def test_pagespeed_insights_help() -> None:
    result = run_script("pagespeed_insights.py", "--help")
    assert result.returncode == 0
    assert "--strategy" in result.stdout


def test_crux_requires_api_key_without_network() -> None:
    import os
    env = os.environ.copy()
    env["CRUX_API_KEY"] = ""
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "crux_metrics.py"), "--origin", "https://example.com"],
        cwd=ROOT, capture_output=True, text=True, check=False, env=env,
    )
    assert result.returncode == 2
    assert "CRUX_API_KEY" in result.stderr


def test_crux_help() -> None:
    result = run_script("crux_metrics.py", "--help")
    assert result.returncode == 0
    assert "--form-factor" in result.stdout

def test_url_inspection_cli_help() -> None:
    result = run_script("url_inspection.py", "--help")
    assert result.returncode == 0
    assert "--site" in result.stdout


def test_url_inspection_rejects_url_outside_property_before_auth() -> None:
    result = run_script("url_inspection.py", "--url", "https://other.example/path", "--site", "sc-domain:example.com")
    assert result.returncode == 2
    assert "within the configured Search Console property" in result.stderr


def test_url_inspection_accepts_domain_subdomains_at_argument_validation() -> None:
    result = run_script("url_inspection.py", "--url", "https://www.example.com/path", "--site", "sc-domain:example.com")
    assert "within the configured Search Console property" not in result.stderr



def test_internal_link_checker_rejects_paths_escaping_build_directory(tmp_path: Path) -> None:
    root = tmp_path / "dist"
    root.mkdir()
    outside = tmp_path / "private.html"
    outside.write_text("<html><body>not part of the build</body></html>", encoding="utf-8")
    (root / "index.html").write_text(
        '<a href="../private.html">Escaping link</a>',
        encoding="utf-8",
    )
    result = run_script("check_internal_links.py", str(root), "--base-url", "https://example.com")
    assert result.returncode == 1
    assert "escapes build directory" in result.stdout


def test_lighthouse_preserves_chrome_sandbox_by_default(tmp_path: Path) -> None:
    import json
    import os

    executable = tmp_path / "fake-lighthouse"
    executable.write_text(
        "#!/usr/bin/env python3\\n"
        "import json, pathlib, sys\\n"
        "args = sys.argv[1:]\\n"
        "output = next(item.split('=', 1)[1] for item in args if item.startswith('--output-path='))\\n"
        "pathlib.Path(output).write_text(json.dumps({'categories': {'seo': {'score': 1}}}))\\n"
        "pathlib.Path(__file__).with_suffix('.args').write_text('\\n'.join(args))\\n",
        encoding="utf-8",
    )
    executable.chmod(0o755)
    result = run_script(
        "run_lighthouse.py", "https://example.com/", "--categories", "seo",
        "--lighthouse-bin", str(executable),
    )
    assert result.returncode == 0, result.stdout + result.stderr
    arguments = executable.with_suffix(".args").read_text(encoding="utf-8")
    assert "--chrome-flags=--headless" in arguments
    assert "--no-sandbox" not in arguments


def test_lighthouse_no_sandbox_requires_explicit_opt_in(tmp_path: Path) -> None:
    executable = tmp_path / "fake-lighthouse"
    executable.write_text(
        "#!/usr/bin/env python3\\n"
        "import json, pathlib, sys\\n"
        "args = sys.argv[1:]\\n"
        "output = next(item.split('=', 1)[1] for item in args if item.startswith('--output-path='))\\n"
        "pathlib.Path(output).write_text(json.dumps({'categories': {'seo': {'score': 1}}}))\\n"
        "pathlib.Path(__file__).with_suffix('.args').write_text('\\n'.join(args))\\n",
        encoding="utf-8",
    )
    executable.chmod(0o755)
    result = run_script(
        "run_lighthouse.py", "https://example.com/", "--categories", "seo",
        "--lighthouse-bin", str(executable), "--no-sandbox",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    arguments = executable.with_suffix(".args").read_text(encoding="utf-8")
    assert "--chrome-flags=--headless --no-sandbox" in arguments
