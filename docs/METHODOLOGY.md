# Audit methodology

## What the engine observes

The current engine observes the HTTP response and static HTML returned to an unauthenticated request. It checks discoverability signals, metadata, basic document structure, accessibility hints, JSON-LD syntax, and a small number of site-level configuration signals.

Checks are informed by public search and web-platform guidance, including:

- [Google Search Essentials](https://developers.google.com/search/docs/essentials)
- [Google SEO Starter Guide](https://developers.google.com/search/docs/fundamentals/seo-starter-guide)
- [Google technical SEO guidance](https://developers.google.com/search/docs/fundamentals/get-started)
- [Sitemaps protocol](https://www.sitemaps.org/protocol.html)
- [Schema.org](https://schema.org/)

A check being present does not guarantee that a search engine will crawl, index, or rank a page. Search behavior and eligibility depend on many factors outside this tool's visibility.

## Prioritization

The current triage score is:

`severity weight × impact × confidence ÷ effort`

Severity weights: critical 5, high 4, medium 3, low 2, info 1. Impact and effort are integer estimates from 1 to 5. Confidence is a value between 0 and 1. This score helps sort work; it is not a ranking score, traffic forecast, or Google metric.

The report's 0–100 heuristic score subtracts fixed penalties for findings by severity. It is intentionally simple and should not be used to compare unrelated sites without considering page count, site type, crawl coverage, and the checks enabled.

## Heuristics and false positives

- Multiple H1 elements are flagged as a structure review, not as an HTML or Google violation.
- Low extracted word count can be caused by client-side rendering, visual interfaces, or intentionally concise pages; it is not an instruction to add filler.
- Missing meta descriptions are opportunities to review snippets, not proof of a ranking penalty.
- `noindex` is surfaced as an observation; private, utility, duplicate, or intentionally excluded pages may be correct to keep out of search results.
- Response time is a single request measurement and is not LCP, INP, CLS, or field Core Web Vitals data.
- Empty alt attributes can be correct for decorative images.

## Coverage limitations

The current release does not render JavaScript, execute browser interactions, inspect authenticated areas, measure field performance, verify Google index status, analyze backlinks, measure keyword positions, or inspect content originality. It also does not infer business strategy or content usefulness from word counts.

Recommendations should be checked by a site owner or qualified operator before implementation.
