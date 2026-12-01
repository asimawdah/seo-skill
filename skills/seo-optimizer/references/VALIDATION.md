# SEO implementation validation gates

Run checks relevant to the site's stack. Do not mark unrun checks as passed.

## Automated local tools

Run against the actual production build output:

- Metadata and duplicate checks: python scripts/validate_metadata.py dist --base-url https://example.com
- JSON-LD syntax/context/type checks: python scripts/validate_jsonld.py dist/
- Internal links and fragments: python scripts/check_internal_links.py dist/ --base-url https://example.com
- Hreflang syntax, self-reference, and local reciprocal links: python scripts/validate_hreflang.py dist/ --base-url https://example.com
- Sitemap structure/locations: python scripts/validate_sitemap.py public/sitemap.xml --base-url https://example.com
- Robots syntax and wildcard blocking: python scripts/validate_robots.py public/robots.txt --base-url https://example.com
- Combined preflight: python scripts/validate_site.py dist --base-url https://example.com --robots public/robots.txt --sitemap public/sitemap.xml
- Rendered route checks: python scripts/run_lighthouse.py https://example.com/

These tools are deterministic technical checks. They do not prove search rankings, Google indexation, schema rich-result eligibility, or field Core Web Vitals. Use live browser, official validator, Search Console, and CrUX evidence when available.

## Source/build gates

- [ ] Existing build, lint, type checks, and tests pass.
- [ ] New SEO behavior has regression tests.
- [ ] No secrets, private data, or unrelated files entered the diff.
- [ ] Existing design, routes, analytics, consent behavior, and accessibility remain intact.

## Rendered route gates

For representative home, category/list, detail/product/service, article, conversion, and localized routes where applicable:

- [ ] Correct HTTP status and direct URL access.
- [ ] Unique and accurate title and meta description.
- [ ] Correct canonical and robots directives.
- [ ] Meaningful main content, headings, and links available in initial/server HTML or supported rendered output.
- [ ] Correct language and reciprocal hreflang where applicable.
- [ ] Structured data parses and matches visible page facts.
- [ ] Social preview metadata uses real production URLs and images.
- [ ] Images have appropriate alternatives, dimensions, and loading priority.

## Site-wide gates

- [ ] robots.txt is reachable and matches intended crawl policy.
- [ ] Sitemap XML parses and contains only intended canonical/indexable URLs.
- [ ] Host/protocol redirects are consistent and have no loops or chains.
- [ ] Important internal links resolve; 404/410 responses are real HTTP errors.
- [ ] No staging URLs, preview hosts, or private routes leak into canonical metadata or sitemaps.

## Experience gates

- [ ] Mobile layout remains usable and accessible.
- [ ] Performance has been measured with a documented method.
- [ ] Field Core Web Vitals and synthetic lab checks are labeled separately.
- [ ] No regressions in key conversion or user flows.

## External verification

- [ ] Search Console ownership/property access confirmed when provided.
- [ ] Sitemap submitted only if explicitly authorized.
- [ ] URL Inspection/indexing checks use authenticated access and are not simulated.
- [ ] External ranking, reputation, backlink, and brand-demand work is listed as external—not represented as a completed code change.

Finish with a short conversational summary. Do not generate an audit document unless asked.
