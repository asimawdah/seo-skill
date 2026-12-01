# SEO Skill Library

SEO Skill is a provider-neutral Agent Skills collection. Install the complete repository or a selected skill with an Agent Skills-compatible installer.

Install the main orchestrator:

    npx skills add asimawdah/seo-skill --skill seo-optimizer -y

Install an individual specialist:

    npx skills add asimawdah/seo-skill --skill technical-seo -y

## Skills

| Skill | Purpose |
|---|---|
| seo-optimizer | End-to-end implementation orchestrator |
| keyword-research | Search demand, query intent, SERP, competitor, and topic research |
| technical-seo | Crawlability, indexing, robots, sitemaps, canonicals, redirects |
| on-page-optimization | Metadata, headings, page content, internal links |
| structured-data | Schema.org and JSON-LD implementation |
| international-seo | Locale routing, hreflang, localized canonicals |
| local-seo | Verified local business and service-area SEO |
| ecommerce-seo | Product, category, variant, feed, and faceted navigation |
| image-video-seo | Media discovery, accessibility, and delivery |
| performance-cwv | Field/lab performance, LCP, INP, CLS |
| seo-migrations | Domain, platform, and URL migrations |
| seo-validation | Build, route, metadata, schema, and regression validation |
| seo-monitoring | Search Console and analytics investigation |
| programmatic-seo | Data-driven page generation, indexation gates, and quality at scale |
| publisher-seo | Editorial, news, author, freshness, and news sitemap behavior |
| digital-pr | Original assets, ethical outreach, and earned authority |
| ai-search-visibility | AI-assisted search discovery, crawler controls, and evidence-based measurement |
| javascript-seo | JavaScript rendering, SSR/SSG, hydration and crawlable routes |
| accessibility-web | Semantic HTML, keyboard, alt text and accessible UX |

The main optimizer routes to specialist skills as needed. Each specialist can also be installed and invoked independently.
