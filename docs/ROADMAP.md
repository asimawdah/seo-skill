# Roadmap

This roadmap describes intended direction, not promises or implemented functionality.

## Foundation — current alpha

- [x] Public URL validation and bounded same-host crawling
- [x] robots.txt enforcement and basic XML sitemap discovery
- [x] Static HTML metadata, headings, links, images, and JSON-LD extraction
- [x] Deterministic findings with evidence and priority hints
- [x] Markdown and versioned JSON reports
- [x] CLI, tests, CI, and security documentation

## Next: broader audit coverage

- [ ] Playwright-based rendering as an optional extra
- [ ] Sitemap index and compressed sitemap support with stricter size limits
- [ ] Internal broken-link and orphan-page analysis
- [ ] Hreflang and international SEO checks
- [ ] Open Graph/Twitter card and social preview validation
- [ ] Schema.org vocabulary and Google rich-result validation integrations
- [ ] HTML report export

## Next: data and optimization workflows

- [ ] Lighthouse and PageSpeed Insights integrations
- [ ] Google Search Console and analytics connectors
- [ ] Content briefs and topic/intent review workflows
- [ ] Internal-link recommendations with destination relevance evidence
- [ ] Baselines, snapshots, and regression reports
- [ ] Provider-neutral LLM adapter interface with opt-in data sharing
- [ ] Draft-only CMS change proposals with diffs and rollback support

## Release readiness gates

Before a stable release, the project needs a larger fixture corpus, an external security review of network handling, cross-platform CI, dependency and license review, semantic versioning, signed release artifacts, and documented compatibility guarantees for the JSON schema and finding codes.
