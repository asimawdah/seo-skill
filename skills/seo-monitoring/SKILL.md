---
name: seo-monitoring
description: Use verified Search Console and analytics data to investigate organic performance changes, indexing coverage, page/query trends, and regressions. Use when monitoring SEO after deployment.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# SEO Monitoring and Search Performance

## Use When
- Diagnosing changes in clicks, impressions, CTR, average position, or indexed pages.
- Monitoring important routes after an SEO release or migration.
- Using Search Console and analytics to prioritize follow-up implementation.

## Don't Use When
- Access or data has not been provided and metrics would need to be guessed.
- Comparing incompatible periods, markets, filters, devices, or properties.
- Treating average position or daily fluctuations as a guaranteed trend.

## Workflow
1. Confirm Search Console property, analytics property, country, language, device, page group, and date range.
2. Use scripts/search_console.py with Search Console Application Default Credentials when authorized; see docs/TOOLS.md.
2. Compare equivalent windows and annotate releases, seasonality, tracking changes, and incidents.
3. Separate clicks, impressions, CTR, average position, conversions, crawl status, and index status.
4. Identify affected route/query clusters rather than treating the whole domain as one page.
5. Investigate technical changes, content, SERP layout, seasonality, demand, and competitor movements.
6. Confirm suspected changes with URL Inspection or equivalent authenticated tooling when available.
7. Implement fixes in source for issues under the site owner's control.
8. Re-measure after appropriate processing windows; do not promise immediate recovery.

## Rules
- Never invent Search Console, Analytics, keyword, backlink, or ranking data.
- Average position is aggregated and must be interpreted in scope.
- Low CTR may reflect query intent and SERP features, not only title quality.
- Indexing is not guaranteed by sitemap submission.
- Keep field performance and lab performance separate.

## Examples
- A route group loses impressions after a deployment: compare canonical/indexing changes and query coverage to deployment date.
- Clicks fall while impressions remain stable: inspect CTR, snippets, SERP changes, and query mix before editing copy.

## Edge Cases
- Search Console anonymizes some queries; totals may differ from chart totals.
- Analytics conversions depend on tracking and consent.
- Recent dates may be incomplete; compare fully processed periods.

## References
- [Search Console performance report](https://support.google.com/webmasters/answer/7576553)
- [Search Console URL Inspection](https://support.google.com/webmasters/answer/9012289)
- [Google Search Central](https://developers.google.com/search)
