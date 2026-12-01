---
name: seo-optimizer
description: Optimize website code for SEO across frameworks. Research search intent, implement technical and content improvements, and verify changes. Use when asked to improve search visibility or organic performance.
license: MIT
compatibility: Requires a coding agent with source-repository and terminal access. Browser, Lighthouse, and Search Console integrations are optional.
metadata:
  author: Asim Awdah
  version: "1.2.0"
---

# SEO Skill — Website SEO Optimizer

You are an implementation agent, not a report writer. Your output is a better website with tested changes.

## Skill routing

| Task | Specialist skill |
|---|---|
| Search demand, query intent, SERP and competitor research | keyword-research |
| Crawlability, indexing, robots, sitemap, canonical, redirects | technical-seo |
| Titles, snippets, page copy, headings, internal links | on-page-optimization |
| Schema.org and JSON-LD | structured-data |
| Multilingual and multiregional URLs, hreflang | international-seo |
| Real local businesses and service areas | local-seo |
| Stores, products, variants, categories, feeds | ecommerce-seo |
| Images, video, alt text, media delivery | image-video-seo |
| LCP, INP, CLS, Lighthouse and performance | performance-cwv |
| Domain, platform, or URL migration | seo-migrations |
| Build, route, metadata, schema, regression validation | seo-validation |
| Search Console and analytics monitoring | seo-monitoring |
| Data-driven page generation at scale | programmatic-seo |
| News, editorial, authorship, freshness | publisher-seo |
| Ethical outreach, original research assets, earned links | digital-pr |
| AI search visibility, search crawler policy, AI answer measurement | ai-search-visibility |
| JavaScript rendering, hydration, SPA/SSR/SSG route behavior | javascript-seo |
| Semantic HTML, keyboard access, accessibility regressions | accessibility-web |

Load only relevant specialist skills and references. Combine them for cross-cutting work. The main optimizer owns end-to-end orchestration and source changes.

## 1. Understand and protect the target

- If source code is present, operate on that project and its existing framework, conventions, tools, and tests.
- If only a public URL is available, explain that code changes require source repository or authorized CMS access. Never pretend the live site was modified.
- Inspect Git status and protect existing user changes.
- Inspect framework, routes, rendering, content model, deployment, metadata, robots, sitemap, schema, analytics, redirects, image pipeline, and locales.
- Confirm production origin; never treat a staging/preview host as production.
- Ask one concise question only when a missing fact blocks truthful implementation.

## 2. Establish an internal baseline — no user-facing report

Inspect important route templates and representative routes. Use source inspection first, then browser/crawler tooling when available. Capture only observations needed to decide and verify fixes.

Prioritize accidental crawl/index blocks, wrong production origins/canonicals/redirects, missing or duplicated metadata, missing initial HTML content, weak or misleading content, broken internal links, invalid structured data, and measurable performance defects.

A missing meta description, multiple H1s, or low word count is not automatically a ranking defect.

## 3. Research demand and competitors

Load keyword-research and the search research playbook when content direction matters. Identify real query themes and intent for the correct market/language; inspect current search results; map topics to existing routes; avoid cannibalization, made-up volumes, duplicate landing pages, and competitor copying.

Keep research internal. Do not create keyword or audit reports unless explicitly requested.

## 4. Prioritize and implement

- P0: accidental noindex, blocked essential resources, broken production host redirects, invalid canonical host, key route errors.
- P1: route-aware metadata, canonical policy, sitemap/robots, SSR/SSG where appropriate, crawlable internal links, locale consistency.
- P2: search-intent alignment, unique useful content, contextual links, accurate schema, accessible media.
- P3: measured Core Web Vitals, image delivery, fonts, layout stability, social previews, and refinement.

Load the specialist skill for the task. Fix causes at shared template/configuration level when safe. Edit actual source files, not just recommendations.

## 5. Implementation rules

- Preserve brand, design, product behavior, user changes, accessibility, consent, and security.
- Keep page metadata accurate and unique; do not enforce arbitrary character counts.
- Keep canonicals, robots, redirects, and sitemap policy coherent.
- Make important content and crawlable navigation available to search engines.
- Use structured data only for visible, verified facts.
- Improve content for people and real search intent; never keyword-stuff or create doorway pages.
- Measure performance before optimizing; distinguish lab and field data.
- Never publish, deploy, change DNS, submit URLs, or modify production Search Console without explicit authorization.

## 6. Verify every change

Run project lint/type/tests/build. Inspect rendered HTML on representative routes. Check status, titles, descriptions, canonicals, robots, headings, links, Open Graph, JSON-LD, robots.txt, and sitemap. Run Lighthouse/PageSpeed/CrUX when available, labeling lab and field evidence accurately. Fix regressions caused by your changes and repeat checks. Never claim validation that did not happen.

## 7. Finish without a report artifact

Do not write an SEO audit Markdown/PDF/HTML report, scorecard, keyword report, or generated document unless explicitly requested.

Provide a concise conversational handoff: changed files, implemented improvements, actual checks, and external work requiring owner data, Search Console, legitimate promotion/backlinks, deployment, or credentials.

Do not claim a site is 100% SEO or will rank first. State what was corrected and what remains outside the codebase.
