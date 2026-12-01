# Architecture

## Product workflow

Website source repository → coding agent loads SEO Skill → discover framework/routes/business facts → internal baseline → specialist skills → implement source changes → run local validators/build/browser checks → fix regressions → hand off verified changes.

There is no default audit-report generation step. The crawler and static validators are optional internal tools.

## Skill system

- seo-optimizer: end-to-end orchestrator.
- keyword-research, technical-seo, on-page-optimization, structured-data: query planning and core page/index signals.
- international-seo, local-seo, ecommerce-seo, publisher-seo, programmatic-seo: site/business model specializations.
- image-video-seo, performance-cwv: media and user experience.
- seo-migrations: high-risk URL/domain/platform transitions.
- seo-validation: post-change checks.
- seo-monitoring and digital-pr: verified external discovery and measurement workflows.
- javascript-seo and accessibility-web: dynamic rendering and accessible semantic implementation.

Skills follow the Agent Skills directory convention: each skill is a folder containing SKILL.md, with optional references and scripts.

## Tooling

- scripts/validate_skill.py: validates skill manifests and local references.
- scripts/validate_metadata.py: checks metadata on built static HTML.
- scripts/validate_jsonld.py: checks JSON-LD syntax and basic context/type presence.
- scripts/validate_sitemap.py: checks sitemap XML and URL constraints.
- scripts/validate_robots.py: checks robots.txt syntax and broad blocking.
- scripts/check_internal_links.py: validates local links and fragment IDs in static builds.
- scripts/run_lighthouse.py: runs Lighthouse without leaving a report file in the site repository.
- scripts/validate_site.py: runs metadata, JSON-LD, internal link, and hreflang checks with optional robots/sitemap validation.
- scripts/search_console.py and scripts/url_inspection.py: authorized read-only Google Search Console data.
- scripts/pagespeed_insights.py: Lighthouse lab diagnostics through PageSpeed Insights.
- scripts/crux_metrics.py: aggregated real-user field metrics.

The Python crawler gathers bounded observations with a deduplicated, size-limited URL frontier and capped sitemap expansion. The analyzers convert them into deterministic internal observations. The website's own framework remains the source of truth for routing, metadata, sitemap generation, rendering, and deployment behavior.

## Separation of concerns

The agent skill owns implementation strategy and source edits. Validators inspect generated output; they never rewrite site files. A coding agent may use its own browser/search capabilities, but any external service receiving page content must be explicitly configured and disclosed.

## Safety and limits

The crawler is sequential, same-host, robots-aware, bounded by page/depth/time/response-size and queue limits, and uses a DNS-pinned HTTP transport by default. Each redirect is revalidated and pinned to its validated destination while preserving the original hostname for HTTP Host and TLS SNI. Explicit caller-supplied transport overrides are trusted and must provide equivalent safeguards. Hosted deployments should enforce network egress policy in addition to application checks. Validators are local checks, not ranking or indexation guarantees. See [SECURITY.md](../SECURITY.md).
