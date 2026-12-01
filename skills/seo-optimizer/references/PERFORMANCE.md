# Performance and Core Web Vitals

Measure the existing site before changing code. Keep lab data and field data separate.

Use scripts/pagespeed_insights.py for lab measurements and scripts/crux_metrics.py for field measurements, as documented in [docs/TOOLS.md](../../../docs/TOOLS.md).

## Core Web Vitals targets

At the 75th percentile of page loads, the current good thresholds are:

| Metric | Good threshold | What it represents |
|---|---:|---|
| Largest Contentful Paint (LCP) | ≤ 2.5 s | Loading performance of the largest visible content element |
| Interaction to Next Paint (INP) | ≤ 200 ms | Responsiveness across user interactions |
| Cumulative Layout Shift (CLS) | ≤ 0.1 | Visual stability |

Confirm current thresholds and methodology in the [web.dev Core Web Vitals documentation](https://web.dev/articles/vitals) before making release claims.

## Diagnose, then change

- Use PageSpeed Insights, Lighthouse, browser performance tools, and field data where access is available.
- Identify the actual LCP element and its critical request chain.
- Optimize image dimensions/formats and responsive sources; do not lazy-load the true LCP image.
- Reserve image/video/ad/embed dimensions to prevent layout shifts.
- Reduce unnecessary JavaScript and long main-thread tasks; defer non-critical third-party code.
- Review font loading and render-blocking CSS without causing flashes or layout instability.
- Investigate backend response time, caching, CDN configuration, and expensive route data loads.
- Use real user field data to validate user experience. A local Lighthouse result is a lab measurement, not field proof.

## Don't optimize score theater

Do not add arbitrary preloads, disable useful features, strip content, or rewrite the application just to chase a single Lighthouse number. Preserve usability, accessibility, consent, and product functionality.
