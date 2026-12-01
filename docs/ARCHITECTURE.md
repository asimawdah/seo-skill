# Architecture

## Pipeline

```text
Target URL
   │
   ▼
URL safety validation ── rejects unsupported schemes and non-public destinations
   │
   ▼
Bounded crawler ───────── robots.txt, sitemap discovery, redirects, scope, limits
   │
   ▼
HTML extraction ───────── title, metadata, headings, links, images, JSON-LD
   │
   ▼
Deterministic analyzers ─ stable finding codes + observed evidence
   │
   ▼
Prioritization ─────────── severity × impact × confidence ÷ effort
   │
   ▼
JSON / Markdown reports
```

## Package map

- `crawler.py`: HTTP client lifecycle, robots policy, sitemap discovery, crawl queue, limits.
- `safety.py`: scheme, credential, hostname, and resolved-address validation.
- `html_parser.py`: dependency-free HTML metadata extraction and JSON-LD parsing.
- `models.py`: typed page, crawl, error, and finding records.
- `analyzers.py`: deterministic page-level and site-level checks.
- `reporting.py`: stable JSON serialization and human-readable Markdown output.
- `cli.py`: argument validation, command execution, and exit codes.

## Extension boundaries

The crawler produces observations, not recommendations. Analyzers convert observations into findings. Reporters consume findings without changing their meaning. Future browser, Search Console, analytics, backlink, CMS, and LLM integrations should follow these boundaries and remain optional.

## Concurrency and scale

The initial engine deliberately uses sequential, rate-limited requests to keep behavior predictable and avoid placing unnecessary load on small sites. A future concurrent crawler must provide per-origin concurrency limits, back-pressure, cancellation, shared robots policy, and deterministic deduplication before it is enabled by default.

## Data contracts

Finding codes are stable identifiers intended for CI and integrations. JSON output is versioned with `schema_version`. Changes to a finding's semantics or report structure must be documented and accompanied by migration notes.
