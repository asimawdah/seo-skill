---
name: seo-migrations
description: Plan and implement safe URL, domain, platform, and site migrations while preserving redirects, canonicals, sitemaps, internal links, and search access. Use before a site move or major URL restructure.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# SEO Site Migration Engineering

## Use When
- Moving to a new domain, protocol, CMS, framework, or URL format.
- Restructuring categories/products/articles or consolidating duplicate URLs.
- Old organic URLs must resolve to new destinations.

## Don't Use When
- No approved destination mapping or rollback plan exists.
- The production domain is not confirmed.
- The user wants mass redirects to the homepage or blanket deletion of old URLs.

## Workflow
1. Inventory old URLs from route data, sitemap, analytics, Search Console, backlinks, and campaigns when available.
2. Create an explicit old-to-new mapping with destination rationale.
3. Mark URLs that should remain, move, consolidate, return 404, or return 410.
4. Preserve equivalent content and intent at destinations where possible.
5. Implement permanent redirects for permanent moves and temporary redirects only for temporary moves.
6. Update internal links, canonicals, hreflang, sitemap, structured data, and feeds.
7. Ensure redirect rules are ordered, host-aware, and free of loops/chains.
8. Test mapped old URLs and important destinations in staging.
9. Prepare deployment sequencing, monitoring, and rollback steps.
10. Submit Search Console actions only when explicitly authorized.

## Rules
- Never redirect unrelated old URLs to the homepage.
- Keep true 404/410 behavior for removed content without a relevant replacement.
- Maintain one-hop redirects to final canonical destinations.
- Do not remove old redirects prematurely.
- A migration may temporarily fluctuate in search; do not promise zero traffic impact.
- Do not deploy or change DNS without authorization.

## Examples
- A product slug changes: redirect the old URL to the same product's new canonical URL.
- A category has no equivalent: keep a useful replacement only if it serves the same intent; otherwise return 404/410.

## Edge Cases
- Query parameters, tracking values, locale routes, case sensitivity, and trailing slash rules create hidden variants.
- Domain moves may involve DNS, CDN, TLS, email, APIs, and mobile apps beyond SEO.
- Large sites need staged validation and monitoring.

## References
- [Google site move guidance](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes)
- [Redirects and Google Search](https://developers.google.com/search/docs/crawling-indexing/301-redirects)
