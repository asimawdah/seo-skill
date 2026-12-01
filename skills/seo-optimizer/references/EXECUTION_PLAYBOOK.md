# Execution playbook

Use this sequence for an actual website optimization task.

## Phase A — Protect

- Read current Git status and diffs.
- Identify uncommitted work and user-generated files.
- Do not reset, clean, stash, or overwrite unrelated changes.
- Record existing test/build state so pre-existing failures are not blamed on SEO changes.

## Phase B — Discover

Inspect framework/router versions, routes and dynamic patterns, page/layout and root document components, CMS/data models, public origin and environment variables, build/test/deploy configuration, robots/sitemap/canonical/redirect/locale/metadata implementations, image pipeline, and available analytics/Search Console configuration.

Create an internal route inventory. Focus on route templates and representative pages rather than treating every URL as a separate hand-authored page.

## Phase C — Baseline without a deliverable

Observe source and rendered output. Verify intended production origin, status codes, redirects, server HTML, indexability, canonical/sitemap coherence, navigation, structured data, mobile rendering, and measured performance. Do not create a user-facing audit file. Findings exist only to guide implementation.

## Phase D — Implement in safe batches

1. Search access blockers and production URL mistakes.
2. Shared metadata infrastructure and unique route metadata.
3. Sitemap, robots.txt, canonical and redirect policy.
4. SSR/SSG/prerendering and route discoverability.
5. Page content, search intent, headings and internal linking.
6. Structured data and localization.
7. Image delivery, accessibility, and measured performance.
8. Regression tests and developer documentation.

Prefer shared utilities and route-aware components over duplicated per-page logic. Do not add abstractions the project does not need.

## Phase E — Verify

Run project checks, inspect built output and route HTML, validate sitemap eligibility, validate structured data, recheck mobile layouts and performance, then review the final diff for unrelated changes, secrets, or invented content.

## Phase F — Handoff

Summarize implementation and actual validation in the conversation. No audit report or scoring file is created by default. Distinguish code-level improvements from external steps that require owner access or search-engine processing.
