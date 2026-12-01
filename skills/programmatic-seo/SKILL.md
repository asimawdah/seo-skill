---
name: programmatic-seo
description: Design and optimize data-driven SEO landing pages at scale using reusable templates, validated records, indexation rules, and unique user value. Use for large generated route sets or programmatic SEO.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# Programmatic SEO

## Use When
- A site generates many location, category, integration, comparison, glossary, or product routes from structured data.
- Building templates that need unique metadata, content, canonical, and sitemap behavior.
- Diagnosing thin, duplicate, empty, or low-value generated pages.

## Don't Use When
- The only goal is to create thousands of keyword variants.
- There is no validated dataset or distinct user value for the proposed route set.
- The site cannot support ongoing data accuracy and content maintenance.

## Workflow
1. Inspect route-generation code, records, templates, data ownership, indexation policy, and current route coverage.
2. Define what makes a generated page genuinely useful and distinct to a visitor.
3. Define eligibility rules using data completeness, uniqueness, freshness, and business relevance.
4. Model page templates with clear page intent, unique user-facing information, meaningful internal links, and accurate metadata.
5. Generate stable URLs and prevent invalid combinations, duplicate permutations, and unbounded filters.
6. Exclude empty, incomplete, near-duplicate, private, preview, and low-value routes from indexing and sitemap output as appropriate.
7. Use structured data only where each record provides the required visible facts.
8. Add tests for empty data, duplicates, stale records, canonical selection, sitemap inclusion, and route status.
9. Review representative samples across the full data distribution before scaling.
10. Monitor indexation and query performance from verified Search Console data and prune/merge routes when value is not sustained.

## Rules
- Scale only pages with a distinct and useful user purpose.
- Never generate doorway pages, location-name swaps, keyword permutations, or empty comparison tables.
- Do not use AI paraphrasing to disguise duplicated thin content.
- Do not index records with missing or unreliable critical attributes.
- Keep generated page facts consistent with the underlying data source.
- Rate limits and crawl budget do not justify mass creation of low-quality URLs.

## Examples
- A directory can generate location pages only for areas with verified listings, unique details, and useful actions.
- An integration catalogue can create one page per supported integration when each page includes real setup steps, capabilities, compatibility, and documentation.

## Edge Cases
- Records can be stale or deleted; use lifecycle policies for redirects, 404/410, and sitemap removal.
- Filters can create infinite combinations; define canonical and crawl rules before launch.
- Some pages become useful only after a critical inventory threshold; gate indexability accordingly.

## References
- [Google Search Essentials and spam policies](https://developers.google.com/search/docs/essentials)
- [Scaled content abuse policy](https://developers.google.com/search/docs/essentials/spam-policies#scaled-content)
