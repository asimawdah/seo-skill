---
name: seo-validation
description: Verify SEO changes in source, rendered HTML, HTTP responses, sitemaps, robots, structured data, and Lighthouse. Use after SEO code changes or in CI regression checks.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# SEO Implementation Validation

## Use When
- After implementing SEO changes in a website repository.
- Building CI checks for sitemap, metadata, robots, JSON-LD, or route consistency.
- Preparing a release and confirming the deployed build matches intended SEO behavior.

## Don't Use When
- Only strategy brainstorming is requested.
- The target build is unavailable and static checks would be misrepresented as live validation.
- Credentials or authorization are missing for a gated platform.

## Workflow
1. Review changed files and understand intended route/indexability policy.
2. Run repository-specific formatting, lint, type checks, tests, and production build.
3. Run SEO Skill metadata, JSON-LD, sitemap, and robots validators.
4. Start the production build locally and inspect rendered HTML across representative route types.
5. Use HTTP checks to validate status codes, redirects, headers, and asset access.
6. Use Lighthouse on representative routes when Chrome and Lighthouse are available.
7. Validate JSON-LD against relevant Google feature requirements when supported; distinguish syntax from eligibility.
8. Check mobile experience and Core Web Vitals using lab and field evidence separately.
9. Fix regressions caused by the implementation and repeat the checks.
10. Report only actual validation evidence in the conversation; do not generate a report artifact.

## Rules
- A validator identifies technical signals, not ranking guarantees.
- Never mark unrun checks as passed.
- Do not auto-submit sitemaps or URLs without explicit authorization.
- Preserve intentional noindex/robots/canonical decisions.
- Validate production-build output, not only source strings.

## Examples
- Validate a static build with scripts/validate_metadata.py --base-url https://example.com dist.
- Run scripts/validate_sitemap.py public/sitemap.xml --base-url https://example.com.
- Run scripts/validate_jsonld.py dist/.
- Run scripts/run_lighthouse.py https://example.com when Chrome and Lighthouse CLI are installed.

## Edge Cases
- An SPA's source HTML may not contain route metadata; verify server-rendered or browser-rendered output.
- A site may intentionally noindex checkout, search, staging, or private routes; encode policy in tests.
- Search Console status requires verified property access and must not be inferred from HTTP success.

## References
- [Lighthouse overview](https://developer.chrome.com/docs/lighthouse/overview)
- [Google Search Essentials](https://developers.google.com/search/docs/essentials)
- [Validation playbook](../seo-optimizer/references/VALIDATION.md)
