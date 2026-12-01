---
name: publisher-seo
description: Optimize editorial, news, magazine, and documentation publishing systems for search through article metadata, authorship, freshness, news sitemaps, and discoverable archives. Use for publisher or newsroom sites.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# Publisher and News SEO

## Use When
- Optimizing newsrooms, magazines, editorial publications, blogs, or large documentation libraries.
- Implementing Article/NewsArticle metadata, author pages, editorial updates, archives, or news sitemap rules.
- Improving discoverability and freshness of timely editorial content.

## Don't Use When
- The site does not publish editorial or news content.
- Publication dates, author identities, sources, or editorial policies are unverified.
- The user wants fake updates, false urgency, fabricated authors, or manipulated news dates.

## Workflow
1. Inspect the CMS/content model for title, author, publisher, original publication date, modification date, section, language, canonical, and media.
2. Ensure each article has a stable URL, unique title, descriptive summary, visible byline, and clear page hierarchy.
3. Implement Article or NewsArticle structured data only when page facts match visible content.
4. Preserve original publication dates; update modified dates only when substantive edits happen.
5. Add author and organization pages that describe real people and editorial processes.
6. Design category/tag archives around reader needs and prevent thin or duplicate archive indexation.
7. Use internal links between related stories, explainers, source material, and topic hubs.
8. Implement news sitemap behavior according to current publisher eligibility and freshness rules where relevant.
9. Keep paywall/subscription markup aligned with the actual user experience and current search documentation.
10. Validate rendered markup, canonical policy, sitemap freshness, and article status behavior.

## Rules
- Never fabricate authors, credentials, quotes, sources, dates, corrections, or first-hand reporting.
- Do not change publication dates simply to appear fresh.
- Preserve canonical attribution for syndicated or republished content.
- Correctly label sponsored/advertising content and follow applicable search spam policies.
- Keep article corrections transparent.
- Do not promise Google News inclusion or Top Stories visibility.

## Examples
- An updated article should change dateModified only after a material editorial update.
- A syndicated story should have a canonical strategy that reflects the publisher/source agreement.

## Edge Cases
- Live blogs and breaking news need clear update timestamps and event context.
- Paywalled content must follow current Google guidance for subscription/access structured data.
- User-generated comments should not be mistaken for editorial body content.

## References
- [Article structured data](https://developers.google.com/search/docs/appearance/structured-data/article)
- [News sitemap guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/news-sitemap)
- [Google News policies](https://support.google.com/news/publisher-center/)
