# SEO Skill agent guidance

This repository is a provider-agnostic website auditing toolkit. Keep product behavior and recommendations independent of any single AI assistant or model API.

## Operating rules

1. Use the deterministic `seo-skill audit <url>` command to gather observations before making recommendations.
2. Read the complete JSON or Markdown report. Distinguish direct observations from heuristics and inferred opportunities.
3. Prioritize by user impact, crawl/indexing risk, implementation effort, and evidence confidence—not by an invented ranking guarantee.
4. Check the relevant source pages and site context before drafting a proposed code or CMS change.
5. Present changes as reviewable diffs or implementation steps. Never publish content, deploy code, change DNS, or write to a CMS without explicit user approval.
6. Do not attempt authenticated, private, internal-network, or out-of-scope URLs. Respect `robots.txt` and the crawler's safety boundaries.
7. Do not send page content to an LLM or external service unless the user explicitly enables an integration and understands what data is shared.
8. Verify each applied change with a new audit and report the before/after evidence.

## Quality requirements

- Keep observations, interpretations, and recommendations clearly separated.
- Cite source URLs and report evidence for factual statements.
- Flag uncertainty and false-positive risk.
- Do not recommend keyword stuffing, doorway pages, cloaking, link schemes, or other search-spam tactics.
- Avoid changing `noindex`, canonical, robots, redirects, or structured data without checking the intended page and indexing strategy.
