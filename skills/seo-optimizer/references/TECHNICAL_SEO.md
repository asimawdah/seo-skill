# Technical SEO implementation playbook

## Crawlability and indexability

- A URL intended for search must be reachable through ordinary crawlable links and must not be accidentally blocked by authentication, noindex, or robots rules.
- Test important routes with their real HTTP status. A visual not-found page returned with status 200 is not an actual 404.
- Keep robots.txt for crawl management. Robots blocking does not reliably remove a known URL from search; use access control or an appropriate noindex response when exclusion is intended.
- Do not assume a sitemap guarantees discovery, crawling, indexing, or ranking. Include canonical, indexable URLs only.
- Verify production host variants, protocol redirects, trailing-slash behavior, and query variants before changing redirects or canonicals.

## Canonicals and duplicates

- Choose canonical destinations from the actual route/content model.
- Use absolute, valid canonical URLs on the intended preferred host.
- Keep sitemap URLs, internal links, redirects, and canonical destinations consistent.
- Do not canonicalize different language versions or materially different pages to the homepage.
- For pagination and filters, follow actual product behavior and current search-engine guidance; do not blindly noindex or canonicalize all variants.

## Rendering and route delivery

- Confirm critical text, links, and metadata are present in HTML/search-accessible rendering.
- Each important route should be directly requestable, not reachable only after a click event or client-side state transition.
- Confirm dynamic routes have deterministic metadata and correct not-found behavior.
- Avoid blocking CSS, JavaScript, or assets required to understand page content.

## Sitemaps and robots

- Generate sitemaps from the canonical route source of truth.
- Exclude noindex, private, redirected, error, preview, and duplicate parameter URLs.
- Escape XML correctly and use absolute production URLs.
- Keep sitemap files/index files within protocol limits; split when needed.
- Verify robots.txt is served from the origin root and references the correct sitemap when appropriate.

## Structured data

- Structured data must describe visible, current page facts.
- Validate JSON syntax, required properties, canonical URLs, images, currency/prices, dates, and availability.
- Do not add review/rating data unless genuine and displayed on the page.
- Schema markup does not guarantee rich results or higher rankings.

## Redirects and migrations

- Preserve the closest relevant destination when a page moves.
- Avoid chains, loops, and irrelevant mass redirects.
- Map every changed URL when a migration is authorized; verify old and new paths.
- Never remove redirects or change URL structure without understanding inbound links, bookmarks, and existing search traffic.

## References

- [Google Search Essentials](https://developers.google.com/search/docs/essentials)
- [Google technical SEO guidance](https://developers.google.com/search/docs/fundamentals/get-started)
- [Sitemaps protocol](https://www.sitemaps.org/protocol.html)
- [Robots.txt introduction](https://developers.google.com/search/docs/crawling-indexing/robots/intro)
