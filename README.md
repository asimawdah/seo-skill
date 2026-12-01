# SEO Skill — AI Website SEO Optimizer

**An open-source, provider-agnostic SEO engineer for real website codebases.**

SEO Skill works inside a website's source repository through a capable coding agent. It inspects the application, understands its routes and content, implements high-value SEO improvements in actual source files, runs project checks, and verifies the result. It is not a report generator.

> SEO Skill can improve technical eligibility, content relevance, discoverability, accessibility, and page experience. No tool can guarantee first place in Google or any other search engine.

## What SEO Skill covers

| Workstream | Implementation |
|---|---|
| Search research | Query intent, competitor/SERP research, topic and route mapping |
| Technical SEO | Crawlability, indexing, status codes, robots, sitemap, canonicals, redirects |
| On-page SEO | Titles, descriptions, headings, copy, navigation, internal links |
| Structured data | Accurate Schema.org and JSON-LD |
| International SEO | Locale routes, hreflang, localized canonicals and content |
| Local SEO | Verified business entities, locations and service areas |
| Ecommerce SEO | Products, variants, category routes, feeds and filters |
| Media SEO | Image/video discovery, alt text, responsive delivery and media sitemaps |
| Performance | Lighthouse, LCP, INP, CLS, images, fonts and delivery |
| Migrations | URL mapping, redirects, canonicals, sitemap and rollback |
| Publisher SEO | Articles, authorship, freshness and news sitemap |
| AI search visibility | Search crawler policy, AI search discovery, and verified visibility measurement |
| Programmatic SEO | Data quality, page templates, indexation gates and route scale |
| Off-site discovery | Original assets, editorial outreach and legitimate earned mentions |
| Monitoring | Search Console, URL Inspection, and analytics investigation |
| JavaScript SEO | SSR/SSG, hydration, rendering and route discoverability |
| Accessibility | Semantic HTML, keyboard access and accessible media |

## Agent-first workflow

1. Inspect the source repository, framework, routes, content model, deployment, and existing SEO.
2. Establish an internal baseline. Do not create a user-facing audit report.
3. Load specialist skills for the site's needs.
4. Research real search intent and relevant competitors when data is available.
5. Implement changes in the actual application files.
6. Run project checks, inspect rendered HTML, validate metadata/schema/sitemap/robots/links, and use Lighthouse when available.
7. Finish with a concise conversational handoff; no report artifact is created by default.

## Install

Install the main orchestrator in an Agent Skills-compatible coding agent:

    npx skills add asimawdah/seo-skill --skill seo-optimizer -y

Install a specialist separately:

    npx skills add asimawdah/seo-skill --skill technical-seo -y

See [the complete skill library](skills/README.md) for all specialist skills.

## Local SEO preflight tools

Python 3.11+ is required. Build the website first, then run the relevant validators against the real build output:

    python scripts/validate_site.py dist --base-url https://example.com \
      --robots public/robots.txt --sitemap public/sitemap.xml

The preflight combines metadata, JSON-LD, internal-link, Hreflang, and optional robots/sitemap checks. Individual tools are documented in [docs/TOOLS.md](docs/TOOLS.md). Tools inspect and validate; they do not modify the site or create audit reports.

For rendered-page checks, install Lighthouse and run:

    npm install --global lighthouse
    python scripts/run_lighthouse.py https://example.com/

## Real-world data integrations

Optional PageSpeed, CrUX and Search Console clients provide separate lab/field/search evidence. They require the relevant Google API configuration and do not save API credentials in the repository:

- [PageSpeed Insights lab measurements](docs/TOOLS.md#pagespeed-insights)
- [CrUX field data](docs/TOOLS.md#chrome-ux-report-crux-field-data)
- [Search Console read-only queries](docs/TOOLS.md#google-search-console--read-only)

## Google data tools

Read-only Search Console Search Analytics and URL Inspection use Google Application Default Credentials with the webmasters.readonly scope. PageSpeed Insights reports lab measurements; CrUX reports aggregated field data. See [docs/TOOLS.md](docs/TOOLS.md) for setup and data limitations.

## Design principles

- Implementation over reports: change the actual website code.
- Provider-neutral: no mandatory Claude, Anthropic, or other model API.
- User-first: no keyword stuffing, doorway pages, fake reviews, hidden content, or link schemes.
- Evidence-based: distinguish source facts, browser measurements, estimates, and assumptions.
- Safe changes: preserve user changes, design, product behavior, privacy, and intentional indexation rules.
- No fabricated data: never invent business facts, prices, authors, analytics, backlinks, or search metrics.
- Verifiable: test the build and rendered output; do not claim unrun checks.

## Scope and limitations

SEO Skill can improve the checked-out site's code and content. It cannot control ranking systems, guarantee indexing, force other sites to link, or submit authenticated Search Console changes without access. Off-site authority and some data integrations require separate authorization and real work.

The included crawler is a local alpha helper with a documented DNS-rebinding limitation. Do not expose it as an unrestricted public URL-fetching service. See [SECURITY.md](SECURITY.md).

## Documentation

- [Main optimizer workflow](skills/seo-optimizer/SKILL.md)
- [All specialist skills](skills/README.md)
- [AI search visibility skill](skills/ai-search-visibility/SKILL.md)
- [Tool reference](docs/TOOLS.md)
- [Execution playbook](skills/seo-optimizer/references/EXECUTION_PLAYBOOK.md)
- [Framework guidance](skills/seo-optimizer/references/FRAMEWORKS.md)
- [Search research](skills/seo-optimizer/references/SEARCH_RESEARCH.md)
- [Technical SEO](skills/seo-optimizer/references/TECHNICAL_SEO.md)
- [Content](skills/seo-optimizer/references/CONTENT.md)
- [Performance](skills/seo-optimizer/references/PERFORMANCE.md)
- [Validation gates](skills/seo-optimizer/references/VALIDATION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Security](SECURITY.md)
- [Privacy](docs/PRIVACY.md)
- [Roadmap](docs/ROADMAP.md)
- [Contributing](CONTRIBUTING.md)

## License

MIT. See [LICENSE](LICENSE).
