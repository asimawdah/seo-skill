# SEO Skill tools

The tools below are local validators. They inspect a built site or URL and return concise console output/exit codes. They do not write audit reports, modify site source, submit URLs, or guarantee rankings.

## Requirements

- Python 3.11+ for the Python validators.
- Lighthouse CLI and a compatible Chrome/Chromium installation for live Lighthouse checks.
- Run from the SEO Skill repository root, or pass absolute paths.

## One-command static preflight

Build the website first, then run:

    python scripts/validate_site.py dist --base-url https://example.com \
      --robots public/robots.txt --sitemap public/sitemap.xml

The combined preflight checks metadata, JSON-LD, internal links, and optional robots/sitemap files. It exits non-zero if any selected check fails.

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

This validator understands file-based static routes (index.html and .html). Dynamic CMS routes need a running application/browser or crawler check.

## Lighthouse

Install Lighthouse and ensure Chrome/Chromium is available:

    npm install --global lighthouse
    python scripts/run_lighthouse.py https://example.com/

By default it checks SEO, accessibility, best practices, and performance. The summary is printed to stdout; the temporary JSON file is removed. Optional CI threshold:

    python scripts/run_lighthouse.py https://example.com/ --fail-under 0.90

A Lighthouse score is a lab result, not a ranking prediction or field Core Web Vitals measurement. Use PageSpeed Insights/CrUX for field context where available.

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
