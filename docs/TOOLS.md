# SEO Skill tools

The tools below are local validation helpers. They inspect a built site or URL and return concise console output/exit codes. They do not write audit reports, modify site source, submit URLs, or guarantee rankings.

## Requirements

- Python 3.11+ for the Python validators.
- Lighthouse CLI and a compatible Chrome/Chromium installation for live Lighthouse checks.
- Run from the SEO Skill repository root, or pass absolute paths.

## Static HTML validation

Check title, meta description, canonical, language, H1 presence, and duplicate metadata in a built static directory:

    python scripts/validate_metadata.py dist --base-url https://example.com

The tool skips routes explicitly marked noindex. Missing descriptions or H1s can be allowed for a project whose own policy treats them as optional:

    python scripts/validate_metadata.py dist --base-url https://example.com --allow-missing-description

Validate JSON-LD syntax and basic context/type presence:

    python scripts/validate_jsonld.py dist/

This is not a full Schema.org or Google rich-result validator. Use Google's Rich Results Test or Search Console enhancement reports where appropriate.

## Sitemap and robots

Validate a local sitemap or sitemap index:

    python scripts/validate_sitemap.py public/sitemap.xml --base-url https://example.com

Validate robots.txt and flag a wildcard full-crawl block:

    python scripts/validate_robots.py public/robots.txt --base-url https://example.com

If a full wildcard block is deliberate (for example, a private preview environment), pass --allow-block-all and document why.

## Internal links

Check local links and fragment IDs across a static build:

    python scripts/check_internal_links.py dist/ --base-url https://example.com

This validator understands file-based static routes (index.html and .html). Client-side routes or dynamic CMS URLs need a running application/browser or crawler check.

## Lighthouse

Run Lighthouse against a deployed/staging route. Lighthouse must be installed and Chrome/Chromium must be available:

    npm install --global lighthouse
    python scripts/run_lighthouse.py https://example.com/

By default it checks SEO, accessibility, best practices, and performance. The JSON summary is printed to stdout; Lighthouse's temporary JSON file is removed automatically. Optional CI threshold:

    python scripts/run_lighthouse.py https://example.com/ --fail-under 0.90

A Lighthouse score is a lab result, not a ranking prediction or field Core Web Vitals measurement. Use PageSpeed Insights/CrUX for field context where available.

## Exit codes

- 0: checks passed.
- 1: one or more checks failed.
- 2: invalid invocation or required tool unavailable.

## Recommended implementation loop

1. Make the code change in the website repository.
2. Build the site.
3. Run the static validators against the actual build output.
4. Run Lighthouse on representative routes.
5. Fix failures caused by the change and repeat the relevant checks.
6. Do not claim checks that were not run.
