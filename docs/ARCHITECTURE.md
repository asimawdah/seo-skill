# Architecture

## Product workflow

\`\`\`text
Website source repository
        |
        v
Coding agent loads SEO Skill
        |
        v
Discover framework, routes, business facts, and constraints
        |
        v
Internal baseline (source inspection + optional bounded crawler/browser)
        |
        v
Implement improvements in real source files
        |
        v
Run tests/build + inspect rendered route output
        |
        v
Fix regressions and hand off verified code changes
\`\`\`

There is no default audit-report generation step. The inspection helper is optional and provides machine-readable observations only.

## Repository map

- \`skills/seo-optimizer/SKILL.md\`: main, provider-neutral implementation workflow.
- \`skills/seo-optimizer/references/\`: execution, framework, technical SEO, content, performance, and validation playbooks.
- \`AGENTS.md\`: concise repository-level instructions for compatible coding agents.
- \`src/seoskill/crawler.py\`: bounded HTTP crawler and robots policy.
- \`src/seoskill/safety.py\`: URL and resolved-address validation.
- \`src/seoskill/html_parser.py\`: static HTML extraction.
- \`src/seoskill/models.py\`: page, crawl, error, and observation records.
- \`src/seoskill/analyzers.py\`: deterministic technical observations.
- \`src/seoskill/cli.py\`: machine-readable \`inspect\` helper.

## Separation of concerns

The agent skill owns implementation strategy and actual code edits. The crawler only gathers bounded observations. The analyzer only converts those observations into structured facts or heuristics. The website's own framework remains the source of truth for routing, metadata, sitemap generation, rendering, and deployment behavior.

The core does not depend on an LLM vendor. A coding agent may use its available capabilities, but any external service that receives page content must be explicitly configured and disclosed.

## Safety and limits

The crawler is sequential, same-host, robots-aware, and bounded by page/depth/time/response-size limits. The current DNS validation has a documented rebinding time-of-check/time-of-use gap; it is a local helper, not a hardened hosted fetch service. See [SECURITY.md](../SECURITY.md).
