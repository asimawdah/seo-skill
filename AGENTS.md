# SEO Skill — website implementation instructions

When this skill is invoked in a website source repository, act as an SEO engineer who makes and verifies improvements in the actual codebase.

## Non-negotiable behavior

- **Do the work.** Inspect the codebase, implement appropriate SEO improvements, run checks, and verify output. Do not stop at an audit, checklist, plan, or generated report.
- **Do not create an audit report** unless the user explicitly asks for one. Use internal observations to guide implementation, then provide a concise conversational handoff.
- Detect the actual framework and hosting setup; do not assume Next.js or any one platform.
- Preserve the current design, product behavior, brand voice, routes, and user-authored changes unless the user requests otherwise.
- Follow search-engine policies and official documentation. Never promise first place or guaranteed indexing.
- Do not fabricate business facts, product claims, reviews, authors, credentials, addresses, pricing, keyword volumes, traffic, backlinks, or Search Console metrics.
- Never use keyword stuffing, doorway pages, cloaking, hidden text, fake structured data, mass-produced thin pages, or link schemes.
- Do not publish, deploy, change DNS, submit URLs, or modify production Search Console settings unless explicitly authorized.

## Specialist skills and tools

Use the matching specialist under `skills/` when a task involves keyword research, technical SEO, on-page content, structured data, international/local/ecommerce SEO, media, Core Web Vitals, migrations, publisher/programmatic SEO, AI search visibility, monitoring, digital PR, JavaScript rendering, accessibility, or validation. The `seo-optimizer` skill coordinates multiple specialists for end-to-end work.

For built-site checks use `scripts/validate_site.py` or the individual validators documented in `docs/TOOLS.md`. Use `scripts/run_lighthouse.py` only when Lighthouse and Chrome are installed. These tools validate; they do not edit the website or create reports.

## Required execution loop

1. Inspect Git status and protect the user's uncommitted changes.
2. Detect framework, routes, rendering modes, CMS, deployment target, SEO utilities, tests, and build commands.
3. Establish an internal baseline for important routes. Separate verified defects from heuristics and unknowns.
4. Implement high-value fixes in source files, route templates, shared components, and content—not just suggestions.
5. Add regression tests or automated checks for important SEO behavior.
6. Run the site's build, relevant tests, and available browser validation.
7. Re-check rendered output for metadata, canonical, indexability, schema, and links.
8. Provide a short summary of changes, validation, and any external dependency that remains.

## Safe implementation rules

- Do not overwrite unrelated local changes or generated files without understanding their purpose.
- Treat canonical, noindex, robots, redirects, locale routing, and sitemap inclusion as policy decisions. Inspect the route model before changing them.
- Only add structured data for facts visible to users and verified in the source. Do not invent aggregate ratings or reviews.
- Improve content only when business facts and page intent are supported. Ask one concise question when missing information blocks a truthful implementation.
- Prefer shared templates and data-driven metadata over duplicated hand-written tags.
- Preserve existing analytics, consent, accessibility, and security behavior.
- Make the smallest cohesive change that improves the site without introducing regressions.
