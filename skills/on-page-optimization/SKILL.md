---
name: on-page-optimization
description: Improve page titles, snippets, headings, content structure, internal links, and search-intent alignment directly in website source files. Use when optimizing a page or shared page template.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# On-Page SEO Optimization

## Use When
- Optimizing a home, product, service, category, landing, article, or documentation page.
- Fixing generic/duplicated titles, weak snippets, poor heading hierarchy, unclear page purpose, or weak internal links.
- Improving search relevance without changing the design or brand voice.

## Don't Use When
- The root cause is a crawl/index blocker; use technical-seo.
- Business facts or intended audience are unknown and cannot be verified.
- The proposed change is keyword stuffing or an arbitrary character-count exercise.

## Workflow
1. Identify route purpose, audience, conversion task, locale, and verified content facts.
2. Review current search intent and query evidence when available.
3. Inspect title, description, canonical, headings, visible copy, links, image context, and layout.
4. Compare the search snippet promise with the page's actual content.
5. Write distinct, natural titles and descriptions for indexable routes.
6. Make the main heading and hierarchy descriptive; multiple H1 elements are not automatically a violation.
7. Improve copy for clarity, completeness, originality, trust, and usefulness.
8. Add contextual internal links where they help visitors.
9. Preserve brand voice, UI, conversion flow, and verified facts.
10. Verify rendered output and add tests for shared metadata components.

## Rules
- Do not use fixed character lengths as pass/fail requirements.
- Search engines may generate snippets from page content rather than the meta description.
- Don't force exact-match keywords where natural language is clearer.
- Don't add filler, duplicated FAQs, fake testimonials, unsupported claims, or fabricated authorship.
- Don't hide text or create crawler-only copy.
- Make each indexable page serve a distinguishable user purpose.

## Examples
- Replace a generic Home title with a truthful title describing the brand and offering.
- A product page should explain verified features, use cases, variants, limits, and next steps—not repeat boilerplate across products.

## Edge Cases
- Programmatic pages should derive metadata from validated records and handle missing fields safely.
- For intentionally noindexed pages, do not manufacture search snippets.
- Ask the owner when needed facts are absent.

## References
- [Google title links](https://developers.google.com/search/docs/appearance/title-link)
- [Google snippets](https://developers.google.com/search/docs/appearance/snippet)
- [Helpful content guidance](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)
- [Content playbook](../seo-optimizer/references/CONTENT.md)
