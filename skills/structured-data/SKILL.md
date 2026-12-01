---
name: structured-data
description: Implement, debug, and validate Schema.org structured data and JSON-LD that accurately matches visible page content. Use for rich-result eligibility and entity understanding tasks.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# Structured Data Engineering

## Use When
- Adding or fixing JSON-LD, Schema.org entities, breadcrumbs, products, articles, organizations, local businesses, or events.
- Resolving structured-data parsing, required-property, or entity consistency issues.
- Building schema utilities shared by route templates.

## Don't Use When
- The page does not display or verify facts required by the proposed schema.
- The only motivation is to add every possible type or promise a rich result.
- A live validator or authenticated property is unavailable but the user expects live-validation claims.

## Workflow
1. Identify the page type and content visible to users.
2. Read relevant Google feature documentation and the Schema.org type definition.
3. Model the page and related entities using stable canonical URLs and identifiers.
4. Implement JSON-LD using the framework's shared metadata/data layer.
5. Include only accurate fields supported by page content or verified first-party data.
6. Check nested entities, URLs, images, dates, currency, price, availability, author, and language.
7. Parse rendered JSON-LD; check duplicate/conflicting entities and page mismatch.
8. Run Rich Results Test or Search Console enhancement checks when available.
9. Add fixtures for representative pages and missing-data cases.

## Rules
- JSON-LD syntax validity is not proof of eligibility.
- Google does not guarantee rich result display even when markup is valid.
- Structured data must describe visible and current page facts.
- Never invent reviews, ratings, prices, availability, addresses, awards, credentials, or authors.
- Do not mark hidden or misleading content.
- Google-specific eligibility requires a currently supported Google feature.
- Keep schema consistent with canonicals and locale.

## Examples
- Product Offer price must match current visible price and ISO currency.
- Article markup should use the real author and dates from the content system.

## Edge Cases
- Omit unsupported optional properties rather than outputting placeholders.
- Connect repeated entities with stable IDs rather than duplicating conflicting organizations.
- Inspect CMS/plugin output before adding another JSON-LD block.

## References
- [Google structured data policies](https://developers.google.com/search/docs/appearance/structured-data/sd-policies)
- [Search gallery](https://developers.google.com/search/docs/appearance/structured-data/search-gallery)
- [Schema.org](https://schema.org/)
