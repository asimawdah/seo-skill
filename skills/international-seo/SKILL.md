---
name: international-seo
description: Implement international and multilingual SEO including locale routing, hreflang, localized canonicals, sitemaps, and genuinely localized content. Use for multi-language or multi-region websites.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# International SEO

## Use When
- A website serves multiple languages, countries, or regional markets.
- Implementing or fixing locale URLs, language negotiation, hreflang, x-default, or alternate sitemap entries.
- Diagnosing duplicate translations or wrong-language canonicals.

## Don't Use When
- The website is genuinely single-language and single-market.
- The owner has not decided which locales or market variants are supported.

## Workflow
1. Identify supported locales, markets, route mappings, and translation source records.
2. Prefer stable, crawlable URL variants for language/region versions where appropriate.
3. Ensure each locale route is directly accessible and renders that language.
4. Implement reciprocal hreflang annotations between equivalent pages, including self-reference.
5. Use valid language/region codes and x-default only when a real default destination exists.
6. Keep each locale canonical pointed to the preferred URL for that language when available.
7. Ensure locale switchers are crawlable links and not only cookie/header based.
8. Add localized sitemap alternates only when route equivalence is verified.
9. Localize titles, descriptions, navigation, content, prices, units, and facts.
10. Test missing translations, fallback routes, alternate clusters, redirects, and rendered output.

## Rules
- Hreflang values must represent real alternate pages.
- Do not canonicalize all translations to one language.
- Do not hide alternate URLs through IP-only or Accept-Language-only redirects.
- The lang attribute helps accessibility and semantics; Google primarily determines language from visible content.
- Never invent regional pricing, addresses, legal statements, or availability.

## Examples
- English and Arabic equivalents should reference one another with reciprocal hreflang and each retain the correct locale canonical.
- A locale without a real translation should not be inserted into every hreflang cluster as a duplicate homepage.

## Edge Cases
- Language and country targeting differ; use language-only tags when no separate regional content exists.
- Include only available, equivalent destinations.
- Query-based locale routing requires explicit canonical and crawlability review.

## References
- [Managing multilingual and multiregional sites](https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites)
- [Localized versions in sitemaps](https://developers.google.com/search/docs/specialty/international/localized-versions)
