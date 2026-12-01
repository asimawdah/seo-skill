---
name: seo-audit
version: 1.0.0
description: Inspect an authorized website using SEO Skill, explain evidence, prioritize opportunities, and prepare reviewable improvements without publishing changes.
---

# SEO Audit Skill

## Purpose

Run a structured, evidence-based SEO audit for a website. This workflow can be used by any coding agent or assistant that can execute local commands; it does not depend on a specific model provider.

## Workflow

### 1. Confirm scope

- Use only a public website the user owns or is authorized to assess.
- Ask for the preferred hostname if the supplied URL has multiple possible production/staging variants.
- Do not crawl authenticated areas or bypass access controls.

### 2. Run the deterministic audit

```bash
seo-skill audit https://example.com --max-pages 100 --max-depth 3 --format json --output seo-report.json
```

Use the Markdown report when the user wants a readable action plan. Keep limits conservative for large sites. The crawler respects robots.txt by default.

### 3. Interpret findings

For each important finding, present:

- **Observation:** what the crawler directly measured or extracted.
- **Evidence:** the URL, status, HTML element, or value reported.
- **Interpretation:** why it may matter, including relevant caveats.
- **Recommendation:** a concrete, minimal next step.
- **Verification:** how to re-run the audit or validate the fix.

Separate technical defects from heuristic warnings. Multiple H1s, low text volume, response latency, or an absent meta description are not automatic proof of a ranking penalty. The report score is a triage heuristic, not a Google score.

### 4. Prepare improvements

- Inspect the affected source files and templates before proposing code changes.
- Prefer small, reviewable diffs with tests.
- Preserve intentional noindex, canonical, redirect, and robots policies unless the user confirms they are wrong.
- Do not fabricate keyword demand, backlinks, traffic, conversion rates, rankings, or Search Console data.
- Never auto-publish or deploy.

### 5. Verify and report

After the user approves and applies changes, run the same audit scope again. Compare finding codes, page coverage, response status, and the specific evidence that changed. Mention new findings or coverage changes so the before/after comparison remains honest.

## Safety

Do not use this workflow to probe private networks, internal hosts, endpoints requiring authentication, or sites outside the user's authorization. Never disable crawler safety restrictions to make an audit succeed. Do not transmit crawl data to an external model or service unless the user explicitly opts in.
