# Getting started

## Install

SEO Skill requires Python 3.11+.

Install directly from the repository until a release is published:

```bash
python -m pip install git+https://github.com/asimawdah/seo-skill.git
```

## Run an audit

```bash
seo-skill audit https://example.com
```

The default run crawls up to 100 pages, follows internal links up to depth 3, uses a 15-second request timeout, limits each response to 2 MB, and waits 150 ms between requests. `robots.txt` is always respected.

## CLI reference

| Option | Default | Description |
|---|---:|---|
| `--max-pages` | `100` | Maximum HTML documents to inspect; accepted range 1–10,000 |
| `--max-depth` | `3` | Internal-link depth; accepted range 0–20 |
| `--timeout` | `15` | Per-request timeout in seconds; accepted range 1–120 |
| `--max-bytes` | `2000000` | Maximum decoded response bytes per URL; accepted range 16 KiB–20 MB |
| `--rate-limit-ms` | `150` | Minimum delay between outbound requests; accepted range 0–10,000 |
| `--format` | `markdown` | `markdown` or `json` |
| `--output` | stdout | Optional report file path |

## Exit codes

- `0`: at least one page was audited.
- `1`: the crawl completed without auditing a page (for example, robots disallowed the target).
- `2`: the audit could not start or a fatal input/network error occurred.

## Programmatic use

```python
from seoskill.analyzers import analyze
from seoskill.crawler import Crawler
from seoskill.reporting import to_markdown

result = Crawler(max_pages=50, max_depth=2).crawl("https://example.com")
findings = analyze(result)
report = to_markdown(result, findings)
print(report)
```

The `CrawlResult`, `PageData`, and `Finding` dataclasses are the current public data structures. The JSON report includes `schema_version` for downstream consumers.
