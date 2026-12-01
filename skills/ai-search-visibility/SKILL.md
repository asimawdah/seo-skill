---
name: ai-search-visibility
description: Improve website eligibility and usefulness for AI-powered search and answer experiences through crawl access, clear content, accurate facts, and verified measurement. Use for AI search visibility or crawler policy questions.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# AI Search Visibility

## Use When
- The owner asks about Google AI Overviews/AI Mode, ChatGPT Search, or other AI-assisted discovery.
- Reviewing robots controls for search crawlers versus model-training crawlers.
- Improving factual clarity, crawlability, media, and Search Console measurement for AI-assisted search experiences.

## Don't Use When
- The user expects guaranteed citations, AI answers, traffic, or ranking positions.
- The request relies on unsupported GEO hacks, fake mentions, keyword chunking, or hidden machine-only content.
- No relevant analytics or Search Console access exists but private performance metrics are requested.

## Workflow
1. Identify the target products and the user's goal: public search discovery, user-triggered retrieval, model training opt-out, or agentic site interaction.
2. Separate crawler purposes and policies. Do not treat search crawlers, training crawlers, and user-triggered fetchers as interchangeable.
3. Inspect robots.txt, CDN/WAF rules, access logs, HTTP status behavior, and relevant vendor-published crawler documentation.
4. Confirm important public pages are crawlable, indexable, internally linked, and provide meaningful text in rendered output.
5. Improve the page's factual accuracy, originality, clear organization, source attribution, and visible product/business details.
6. Keep structured data accurate and consistent with visible content; do not add special schema solely for AI answers.
7. Use normal image/video SEO and accessible semantic HTML to make relevant media and content understandable.
8. Add or maintain vendor-specific crawler rules only after the owner chooses the intended access/training policy.
9. Measure with available Search Console reports and verified product analytics; distinguish observed citations from estimates.
10. Re-check crawler access and rendered content after changes.

## Rules
- Google states that its AI Search features use the same foundational Search eligibility and people-first SEO practices; there are no additional special technical requirements for AI Overviews or AI Mode.
- Do not promise citations or inclusion in an AI response.
- Do not create llms.txt as a Google ranking/AI Search requirement. Maintain it only when the owner has a documented consumer or internal use case.
- Separate OpenAI OAI-SearchBot search discovery from GPTBot model-training controls. The owner's policy may differ for each.
- Never block or allow crawlers blindly. Confirm the business/privacy intent and current official vendor documentation.
- Do not fabricate brand mentions, reviews, citations, sources, credentials, or popularity.
- Do not rewrite useful content into artificial chunks or mass-produce low-value pages.
- Preserve privacy, legal, licensing, and content access controls.

## Examples
- A publisher wants to appear in ChatGPT Search but keep content out of model training: inspect OAI-SearchBot and GPTBot policy separately, then change only the rules the owner authorizes.
- A site wants Google AI Overviews visibility: improve ordinary crawl/index eligibility and original content; do not add special schema or llms.txt as a supposed requirement.

## Edge Cases
- CDN/WAF controls can block a crawler even when robots.txt allows it; inspect logs and vendor-published IP information where required.
- A bot's user-agent string can change. Re-check official vendor documentation before hardcoding rules.
- Search Console AI performance data is property- and feature-dependent; never simulate access or invent metrics.
- Agentic browsing capability is different from search indexing and AI citation.

## References
- [Google AI features and your website](https://developers.google.com/search/docs/appearance/ai-features)
- [Google AI optimization guide](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)
- [OpenAI crawler documentation](https://developers.openai.com/api/docs/bots)
- [Google Search Essentials](https://developers.google.com/search/docs/essentials)
