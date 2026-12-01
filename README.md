# SEO Skill — AI Website SEO Optimizer

**An open-source, provider-agnostic SEO engineer for real website codebases.**

SEO Skill works inside a website's source repository through a capable coding agent. Its job is not to produce an audit document. It inspects the application, understands its routes and content, implements high-value SEO improvements in actual source files, runs project checks, and verifies the result.

Open the website repository in your coding agent, load this skill, then ask:

> Optimize this website for SEO. Inspect the whole project, implement the necessary improvements, and verify the result. Do not create a report.

The agent should change the site—not stop after listing problems.

> **Important:** SEO Skill can improve technical eligibility, content relevance, discoverability, accessibility, and page experience. No tool can guarantee first place in Google or any other search engine. Rankings, crawling, indexing, and search features depend on independent systems, competition, reputation, links, demand, location, and many other factors.

## What SEO Skill does

| Workstream | What it changes in the website |
|---|---|
| Technical SEO | Fixes crawl/index blockers, HTTP metadata, canonical rules, redirects, robots.txt, and XML sitemap generation |
| Page metadata | Implements unique, accurate titles, descriptions, canonical URLs, Open Graph, and social metadata |
| Rendering | Improves SSR/SSG/prerendering so important content and links are present in crawlable HTML |
| Search research | Maps real search intent, queries, competitors, and content gaps to appropriate existing routes |
| Content | Improves page structure, headings, clarity, helpfulness, completeness, and factual accuracy |
| Internal linking | Adds contextual links, improves navigation and breadcrumbs, and removes broken or misleading links |
| Structured data | Adds valid JSON-LD only when it accurately describes visible, verified page content |
| International SEO | Implements locale URLs, hreflang, localized canonicals, and sitemap alternates where appropriate |
| Images and media | Improves alt text, dimensions, responsive delivery, formats, and loading priority |
| Performance | Measures and improves Core Web Vitals without breaking the experience |
| Validation | Runs builds, tests, route checks, crawls, and available browser/search validators after code changes |

## Agent-first workflow

1. **Understand the site.** Inspect the repository, framework, routes, rendering strategy, content model, deployment setup, and existing SEO configuration.
2. **Establish the baseline internally.** Use source inspection and browser/crawler measurements to find real issues. Do not create a user-facing audit report.
3. **Research intent and gaps.** Use available search data and current competitor results for the correct market/language; do not invent volumes or copy competitor content.
4. **Implement changes.** Edit the actual application files, metadata utilities, route templates, content, sitemap, robots rules, schema, and performance hotspots as appropriate.
5. **Verify the implementation.** Run project checks, inspect server-rendered HTML, validate routes and metadata, and use browser/Lighthouse/Search Console tools when available.
6. **Finish with a concise handoff.** Summarize changed files, implemented fixes, validation results, and external dependencies. Do not generate a standalone report unless explicitly requested.

## Use it in a website repository

1. Open the target website's source repository in a coding agent that supports Agent Skills.
2. Install with `npx skills add asimawdah/seo-skill --skill seo-optimizer -y`, or make the complete `skills/seo-optimizer` directory available manually.
3. Ask the agent to optimize the website and implement the changes directly.
4. Review the code diff and validation before deployment.

Example requests:

- "Optimize the whole site for SEO and implement the fixes."
- "Fix technical SEO and indexing without changing the visual design."
- "Improve SEO for product and pricing routes, including structured data."
- "Make the Arabic and English versions use correct canonical and hreflang tags."
- "Improve Core Web Vitals while preserving the current UI."

A URL alone is not sufficient to safely change a website's code. When only a public URL is available, the agent can inspect it, but it must request the source repository or authorized CMS access before claiming to have implemented changes.

## Optional inspection helper

The Python package includes a bounded, robots-aware crawler and deterministic HTML observations. It is an internal aid for the optimizer—not the product's final output and not a report generator.

```bash
python -m pip install -e '.[dev]'
seo-skill inspect https://example.com --max-pages 100 --max-depth 3
```

The command writes structured JSON to standard output for agent-side analysis. It does not create Markdown/PDF/HTML reports and does not modify the live site. Actual optimization happens in the website source repository through the coding agent.

## Design principles

- **Implementation over documentation:** make real, reviewable website changes by default.
- **Provider-neutral:** no Claude-only instructions or mandatory LLM API.
- **User-first SEO:** optimize for people and accurate search understanding, never search-engine tricks.
- **Evidence-based:** distinguish source facts, browser measurements, estimates, and assumptions.
- **Safe changes:** preserve existing routes, design, user changes, privacy boundaries, and intentional indexing rules.
- **No fabricated signals:** never invent reviews, authorship, addresses, prices, credentials, analytics, backlinks, or search metrics.
- **Verifiable:** prove changes with tests and rendered output, not claims that a checklist was completed.

## Scope and limitations

SEO Skill can improve code and content in the checked-out project. It cannot control search engine ranking systems, guarantee indexing, force other sites to link, or submit authenticated Search Console changes without access. External/off-site work must be identified rather than simulated.

The included crawler is a local alpha helper. It has documented SSRF/DNS-rebinding limitations and must not be exposed as an unrestricted public URL-fetching service. See [SECURITY.md](SECURITY.md).

## Documentation

- [Main optimizer workflow](skills/seo-optimizer/SKILL.md)
- [Execution playbook](skills/seo-optimizer/references/EXECUTION_PLAYBOOK.md)
- [Framework guidance](skills/seo-optimizer/references/FRAMEWORKS.md)
- [Technical SEO playbook](skills/seo-optimizer/references/TECHNICAL_SEO.md)
- [Search and competitor research](skills/seo-optimizer/references/SEARCH_RESEARCH.md)
- [Content playbook](skills/seo-optimizer/references/CONTENT.md)
- [Performance playbook](skills/seo-optimizer/references/PERFORMANCE.md)
- [Validation gates](skills/seo-optimizer/references/VALIDATION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Security](SECURITY.md)
- [Privacy](docs/PRIVACY.md)
- [Roadmap](docs/ROADMAP.md)
- [Contributing](CONTRIBUTING.md)

## License

MIT. See [LICENSE](LICENSE).
