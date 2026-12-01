---
name: javascript-seo
description: Improve SEO for JavaScript-heavy websites and single-page applications by validating server rendering, hydration, route delivery, metadata, crawlable links, and rendered content. Use for React, Vue, Angular, and client-rendered routes.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# JavaScript SEO and Rendering

## Use When
- Important routes use React, Vue, Angular, Svelte, or another client-side framework.
- Metadata or content appears only after JavaScript execution.
- Search engines discover empty HTML shells, hash-based routes, or interaction-only navigation.
- Hydration or client routing causes inconsistent content.

## Don't Use When
- The site is already server-rendered and the issue is unrelated to JavaScript.
- A framework rewrite is proposed without evidence of a crawl/render problem.
- The user wants crawler-only or user-agent-specific content.

## Workflow
1. Inspect framework/router versions, SSR/SSG/prerender configuration, route patterns, hydration, client data loading, and head/metadata utilities.
2. Compare raw HTTP HTML with browser-rendered DOM for representative routes.
3. Verify key text, headings, links, metadata, canonicals, and JSON-LD after rendering.
4. Check important URLs load directly and return correct status codes, not only through in-app navigation.
5. Prefer framework-native SSR, SSG, streaming, or prerendering when it improves critical content availability without unnecessary complexity.
6. Use real anchor elements with href values for crawlable navigation; don't rely solely on click handlers or hash routes.
7. Ensure metadata updates correctly during client route changes and does not duplicate stale tags.
8. Avoid hiding primary content behind gestures or interaction flows that block intended search access.
9. Test hydration errors, network failures, loading states, and direct navigation to nested routes.
10. Re-run rendered browser/Lighthouse checks after source changes.

## Rules
- Do not implement cloaking, crawler-only HTML, or deceptive dynamic rendering.
- Do not force SSR for every route without evidence and framework-specific review.
- Avoid exposing private or authenticated content to crawlers through prerendering.
- Verify metadata matches the final route, not the initial app shell.
- Rendered DOM checks do not replace HTTP status, robots, canonical, and sitemap validation.

## Examples
- A React app returns the same generic title and empty main element for every route: implement route-aware metadata and SSR/prerender for important public routes, then verify raw HTML.
- A product page works only after navigating from the homepage: ensure direct URL loading works and the server returns the correct route.

## Edge Cases
- Hydration and API requests may personalize content; keep private/user-specific data out of public indexed HTML.
- Search engines may render JavaScript differently or later than browsers; prioritize server-rendered critical content.
- Client navigation can retain stale head tags; test route transitions and direct loads.
- Lazy-loaded content should remain discoverable without misleading interactions.

## References
- [Google JavaScript SEO basics](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics)
