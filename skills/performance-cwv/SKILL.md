---
name: performance-cwv
description: Measure and improve Core Web Vitals, loading performance, responsiveness, layout stability, and browser rendering. Use when optimizing LCP, INP, CLS, Lighthouse, or real-user experience.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# Performance and Core Web Vitals

## Use When
- A website is slow, unstable, or has poor Lighthouse/PageSpeed results.
- Optimizing LCP, INP, CLS, images, fonts, server response, JavaScript, or third-party scripts.
- Establishing performance budgets or regression tests.

## Don't Use When
- No measurement exists and the proposal is speculative or disruptive.
- A lab score is expected to prove real-user or ranking improvement.
- Performance changes would remove important functionality or accessibility.

## Workflow

Use scripts/pagespeed_insights.py for controlled Lighthouse lab diagnostics and scripts/crux_metrics.py for aggregated real-user field metrics. Configure API keys as described in docs/TOOLS.md. Never label lab results as field data.

1. Identify production routes, devices, network conditions, and critical user flows.
2. Collect field data from CrUX/Search Console/PageSpeed Insights when available.
3. Run repeatable lab tests with Lighthouse/Chrome DevTools; label lab and field evidence separately.
4. Inspect traces and identify LCP element, long tasks, layout shifts, request chain, and server bottlenecks.
5. Fix root causes: oversized media, render-blocking resources, poor caching, excessive JS, layout shifts, fonts, data requests, and third-party overhead.
6. Use framework-native SSR/streaming/code splitting/image/font capabilities where appropriate.
7. Preserve semantics, accessibility, consent, analytics integrity, and conversion flows.
8. Re-run tests on the same routes and comparable conditions.
9. Compare field evidence only after a suitable collection window.

## Rules
- Good Core Web Vitals at the 75th percentile: LCP ≤2.5s, INP ≤200ms, CLS ≤0.1. Verify current guidance before release claims.
- A single Lighthouse run is a lab observation, not field Core Web Vitals.
- A passing Lighthouse score does not guarantee rankings.
- Do not preload every asset or lazy-load the actual LCP image.
- Avoid score-chasing that reduces usability or functionality.

## Examples
- If the hero image is the measured LCP element, serve correct responsive dimensions and ensure it is discoverable early.
- If INP is poor because of a long task, inspect and split the work instead of adding arbitrary spinners.

## Edge Cases
- Field data may aggregate many pages; a URL lab test may not represent the origin.
- Third-party scripts may be outside the codebase; identify the owner and propose controlled loading.
- Low-powered mobile devices need separate measurement.

## References
- [web.dev Core Web Vitals](https://web.dev/articles/vitals)
- [Lighthouse](https://developer.chrome.com/docs/lighthouse/overview)
- [PageSpeed Insights](https://developers.google.com/speed/docs/insights/v5/about)
