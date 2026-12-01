---
name: technical-seo
description: Implement and validate crawling, indexing, HTTP status, robots.txt, sitemap, canonical, redirects, rendering, and internal URL architecture. Use for technical SEO problems or site-wide search access fixes.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# Technical SEO Engineering

## Use When
- Search engines cannot crawl, render, or index intended pages.
- Fixing robots.txt, XML sitemaps, canonicals, redirects, duplicate URLs, or status codes.
- Investigating soft 404s, crawl traps, JavaScript rendering, or staging URLs in production.
- Preparing technical SEO or CI regression checks.

## Don't Use When
- The issue is solely content strategy or backlinks.
- A change would override an intentional privacy/indexing policy without owner approval.

## Workflow
1. Inspect routing, deployment/CDN configuration, production origin, headers, robots, sitemap, canonical utilities, and route data.
2. Confirm the actual production host and protocol; never infer it from a preview URL.
3. Check important route status codes, direct access, redirect chains/loops, and host variants.
4. Inspect robots.txt and confirm required CSS/JS resources are not blocked.
5. Inspect HTML and HTTP indexability directives, distinguishing intentional exclusions from mistakes.
6. Verify canonical targets against actual content and same-language variants.
7. Verify sitemap URLs are canonical, indexable, successful, and generated from the route source of truth.
8. Check crawlable links, pagination, filters, query parameters, orphan routes, and infinite URL spaces.
9. Inspect server-rendered HTML for critical content, metadata, links, and canonical output.
10. Implement the smallest safe change, add tests, and validate affected routes and sitemap/robots output.

## Rules
- robots.txt controls crawling; it is not a reliable way to remove URLs from the index.
- Use noindex or access control when exclusion is intended.
- Do not blindly canonicalize every page to the homepage.
- Keep sitemap, canonical, internal links, and redirects consistent.
- Return real 404/410 statuses for removed resources.
- Do not redirect every unknown URL to the homepage.
- Avoid crawl traps and unbounded parameter combinations.
- Preserve intentionally private, duplicate, staging, and utility routes.
- Sitemap submission is a hint, not an indexing guarantee.

## Examples
- A branded 404 page returns HTTP 200: correct the framework status behavior.
- A sitemap lists noindex or redirected URLs: fix the generator to emit eligible canonical URLs only.
- A robots rule blocks assets required for rendering: narrow the rule after verifying crawler needs.

## Edge Cases
- CDN caching may serve stale robots or sitemap files; validate origin and edge separately.
- Reverse proxies can modify host, scheme, path, and status. Inspect deployed responses.
- Robots directives can differ by user agent; do not assume all bots receive the same policy.

## References
- [Google crawling and indexing](https://developers.google.com/search/docs/fundamentals/how-search-works)
- [Robots.txt](https://developers.google.com/search/docs/crawling-indexing/robots/intro)
- [Sitemaps](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap)
- [Canonical URLs](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls)
- [Technical SEO playbook](../seo-optimizer/references/TECHNICAL_SEO.md)
