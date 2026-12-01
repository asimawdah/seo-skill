# SEO Skill

**Open-source, provider-agnostic website auditing and optimization toolkit.**

SEO Skill crawls a public website, inspects its observable technical and on-page signals, and turns evidence into a prioritized improvement plan. It is designed as an extensible foundation for developers, site owners, agencies, and AI assistants—not as a plugin for one model vendor.

> **Project status:** Alpha. The first release provides a bounded HTTP/HTML crawler, a deterministic rule engine, and Markdown/JSON reports. Browser rendering, field-performance data, Search Console integrations, and automated CMS changes are not implemented yet.

## What it checks today

| Area | Checks in the current engine |
|---|---|
| Crawlability | HTTP errors, redirects, robots.txt, XML sitemap discovery, crawl depth and scope |
| On-page SEO | Page titles, meta descriptions, H1 headings, canonical declarations, duplicate metadata |
| Indexing signals | `noindex` directives and cross-host canonical targets |
| Accessibility and experience | HTML language, viewport declaration, image alternative text |
| Structured data | JSON-LD syntax and discovered `@type` values |
| Performance signals | HTML response time and response size (not Core Web Vitals) |
| Content heuristics | Very low extracted text volume, clearly marked as a heuristic |

Every finding includes a stable code, severity, category, affected URL, observed evidence, recommended action, and transparent triage score. Recommendations are suggestions for human review; the crawler never changes a site.

## Quick start

Requires Python 3.11 or newer.

```bash
git clone https://github.com/asimawdah/seo-skill.git
cd seo-skill
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
python -m pip install --upgrade pip
python -m pip install .

seo-skill audit https://example.com
```

Create a JSON report for automation:

```bash
seo-skill audit https://example.com \
  --max-pages 250 \
  --max-depth 4 \
  --format json \
  --output reports/example-audit.json
```

Create a Markdown action plan:

```bash
seo-skill audit https://example.com --format markdown --output reports/example-audit.md
```

Use `seo-skill audit --help` to see all options.

## Example report

```markdown
### 1. [HIGH] Missing page title
- Category: on-page
- URL: https://example.com/products/widget
- Evidence: <title> not found or empty.
- Recommended action: Add a distinct, descriptive title that accurately summarizes the page.
```

## Design principles

- **Model-agnostic:** the core engine does not call an LLM or require API keys.
- **Evidence before advice:** each finding is tied to an observed page or response.
- **Safe by default:** public HTTP(S) URLs only, bounded response sizes, page/depth limits, explicit redirects, and `robots.txt` enforcement.
- **Respectful crawling:** a configurable delay is applied between requests; defaults are intentionally conservative.
- **Human-controlled changes:** no auto-publishing, CMS writes, form submissions, or destructive actions.
- **Composable:** crawl data, findings, and report formats have explicit Python interfaces and versioned JSON output.
- **Honest scoring:** the report score is an internal issue-triage heuristic, not a Google score or a ranking prediction.

## Security and privacy

SEO Skill is intended to run locally against sites you are authorized to assess. It blocks localhost and non-public IP destinations, validates redirects, restricts crawling to the exact hostname supplied by the operator, disables ambient proxy configuration, and does not send site content to an AI provider. URL validation alone cannot fully prevent DNS rebinding when the HTTP client resolves a hostname again at connection time; see [SECURITY.md](SECURITY.md) before embedding the crawler in a network service.

No crawl data is uploaded by this tool. Reports are written only to the destination you specify (or standard output). See [Privacy](docs/PRIVACY.md) and [Security](SECURITY.md).

## Documentation

- [Getting started and CLI reference](docs/GETTING_STARTED.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Audit methodology and scoring](docs/METHODOLOGY.md)
- [Security model and responsible use](SECURITY.md)
- [Privacy](docs/PRIVACY.md)
- [Integrations and extension points](docs/INTEGRATIONS.md)
- [Roadmap](docs/ROADMAP.md)
- [Contributing](CONTRIBUTING.md)

## Roadmap

The planned direction is broader than a one-shot technical audit:

1. Browser-rendered audits for JavaScript-heavy applications.
2. Core Web Vitals and Lighthouse data, clearly separated from synthetic HTTP measurements.
3. Google Search Console and analytics connectors with explicit user-provided credentials.
4. Content briefs, internal-link opportunities, structured-data validation, and international SEO.
5. Optional LLM adapters for evidence-grounded explanations and draft fixes across multiple providers.
6. CMS-specific change proposals with diffs, approval gates, backups, and rollback—not unattended publishing.

See the [roadmap](docs/ROADMAP.md) for scope and acceptance criteria.

## License

MIT. See [LICENSE](LICENSE).
