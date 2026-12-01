# SEO Skill tools

The tools below are local validators. They inspect a built site or URL and return concise console output/exit codes. They do not write audit reports, modify site source, submit URLs, or guarantee rankings.

## Requirements

- Python 3.11+ for the Python validators.
- Lighthouse CLI and a compatible Chrome/Chromium installation for live Lighthouse checks.
- Run from the SEO Skill repository root, or pass absolute paths.

## Bounded crawler

Inspect a public site to collect internal observations for an SEO coding agent:

    seo-skill inspect https://example.com --max-pages 100 --max-queued-urls 10000

The crawler respects robots.txt, stays on the starting hostname, pins its default HTTP connections to validated public IP addresses, and enforces bounded page, depth, timeout, response-size, and queue limits. TLS verification and the original HTTP Host header continue to use the requested hostname. `--max-queued-urls` controls the maximum pending URLs (1-100000; default: 10000). Duplicate URLs are coalesced before they enter the queue. Sitemap expansion is capped by the same frontier limit; URLs that cannot be queued contribute to `skipped_count`.

The command writes machine-readable observations to stdout for agent use. It does not create an audit report or modify the target site.

## One-command static preflight

Build the website first, then run:

    python scripts/validate_site.py dist --base-url https://example.com \
      --robots public/robots.txt --sitemap public/sitemap.xml

The combined preflight checks metadata, JSON-LD, internal links, Hreflang, and optional robots/sitemap files. It exits non-zero if any selected check fails.

## Individual validators

Check title, description, canonical, language, H1 presence, and duplicate metadata:

    python scripts/validate_metadata.py dist --base-url https://example.com

Validate JSON-LD syntax and basic context/type presence:

    python scripts/validate_jsonld.py dist/

This is not a full Schema.org or Google rich-result validator. Use Google's Rich Results Test and Search Console enhancement checks where appropriate.

Validate a local sitemap or sitemap index:

    python scripts/validate_sitemap.py public/sitemap.xml --base-url https://example.com

Validate robots.txt and flag a wildcard full-crawl block:

    python scripts/validate_robots.py public/robots.txt --base-url https://example.com

If a full wildcard block is deliberate (for example, a private preview), pass --allow-block-all and document why.

Check hreflang syntax, self-references, and reciprocal alternates within the local build:

    python scripts/validate_hreflang.py dist/ --base-url https://example.com

Cross-domain alternate destinations cannot be fetched or verified by this static tool; use browser/HTTP validation for those.

Check local links and fragment IDs:

    python scripts/check_internal_links.py dist/ --base-url https://example.com

This validator understands file-based static routes (index.html and .html). It rejects local links that resolve outside the build directory, even if the target file exists on disk. Dynamic CMS routes need a running application/browser or crawler check.

## Lighthouse

Install Lighthouse and ensure Chrome/Chromium is available:

    npm install --global lighthouse
    python scripts/run_lighthouse.py https://example.com/

By default it checks SEO, accessibility, best practices, and performance while keeping Chrome's sandbox enabled. The summary is printed to stdout; the temporary JSON file is removed. Only disable the sandbox with `--no-sandbox` inside an isolated, trusted container where Chrome cannot run sandboxed; do not use this flag as a general CI workaround. Optional CI threshold:

    python scripts/run_lighthouse.py https://example.com/ --fail-under 0.90

A Lighthouse score is a lab result, not a ranking prediction or field Core Web Vitals measurement. Use PageSpeed Insights/CrUX for field context where available.

## PageSpeed Insights

PageSpeed Insights calls Lighthouse remotely for a public URL and returns lab diagnostics:

    export PAGESPEED_API_KEY="your-key"
    python scripts/pagespeed_insights.py https://example.com/ --strategy mobile

The API key is optional for limited use. The tool reports Lighthouse lab categories and selected lab metrics only. It does not use PSI's legacy field-data payload.

## Chrome UX Report (CrUX) field data

Create a Google Cloud API key with Chrome UX Report API enabled:

    export CRUX_API_KEY="your-key"
    python scripts/crux_metrics.py --origin https://example.com --form-factor PHONE
    python scripts/crux_metrics.py --url https://example.com/pricing --form-factor DESKTOP

CrUX contains aggregated real-user data for a rolling collection period. A URL/origin may have no record when Chrome usage is insufficient. The tool returns p75 percentiles and histograms with collection metadata.

## Google Search Console — read-only

Install the optional Google auth dependency:

    python -m pip install '.[google]'

Configure Google Application Default Credentials with the read-only webmasters scope, or use a service account explicitly granted access to the Search Console property. Then:

    python scripts/search_console.py \
      --site "sc-domain:example.com" \
      --start-date 2026-10-01 --end-date 2026-10-31 \
      --dimensions query,page --row-limit 1000

The client requests only webmasters.readonly and calls Search Analytics query. It does not submit sitemaps, inspect URLs, change properties, or write to Search Console.

Search Console dates use Pacific Time. Its API returns top rows, not necessarily every row; queries can be anonymized, and recent data may be incomplete. Compare equivalent finalized date ranges and interpret missing rows carefully.

Inspect the indexed version of an individual URL:

    python scripts/url_inspection.py --site "sc-domain:example.com" --url https://example.com/page

This API reads Google's indexed snapshot, not the live deployment. It does not request reindexing or submit any URL. Use HTTP, browser rendering, and Lighthouse checks to inspect the current deployed page.

### Inspect an indexed URL

Use URL Inspection to read Google's stored index snapshot for a URL:

    python scripts/url_inspection.py --site "sc-domain:example.com" --url https://example.com/page

The API uses the same Google ADC setup and webmasters.readonly scope. The URL must belong to the configured property. This endpoint reports the indexed version, not a live test of the current deployment; live rendering and current HTTP behavior must be checked separately. It does not request indexing or submit URLs.

## Credentials and privacy

- Never put API keys, OAuth tokens, service-account JSON, or credentials in the website repository.
- Use environment variables for PageSpeed/CrUX API keys and standard Google ADC for Search Console.
- Do not commit .env files or credential files.
- Review the target property, dates, dimensions, and form factor before sharing results.
- API tools print machine-readable observations to stdout; they do not save reports.

## Skill validation

Validate every bundled Agent Skill and its local Markdown references:

    python scripts/validate_skill.py --all

## Exit codes

- 0: checks passed.
- 1: one or more checks failed.
- 2: invalid invocation or required tool unavailable.

## Recommended implementation loop

1. Make a code change in the website repository.
2. Build the site.
3. Run the static validators against actual build output.
4. Run Lighthouse on representative routes.
5. Fix failures caused by the change and repeat.
6. Do not claim checks that were not run.
