---
name: local-seo
description: Improve local business website visibility with verified location pages, local entity information, local structured data, and reputation-aware content. Use for businesses serving a geographic area.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# Local SEO

## Use When
- A real business serves customers at a physical location or defined service area.
- Improving location/service pages, contact details, local entity markup, hours, and locally relevant content.
- Preparing website changes that support a business profile.

## Don't Use When
- The organization is online-only and has no genuine local intent.
- The owner has not verified address, service area, hours, phone, or business facts.
- The request is to fabricate reviews, listings, locations, or local landing pages.

## Workflow
1. Confirm the business model: storefront, hybrid, or service-area business.
2. Collect verified name, address/service area, phone, hours, categories, services, and URLs.
3. Ensure visible business information matches the owner's source of truth.
4. Create useful location/service pages only for real locations or distinct service areas.
5. Add LocalBusiness or more specific markup when supported by visible facts.
6. Make contact, directions, service details, and conversion actions accessible on mobile.
7. Ensure local pages contain unique useful information, not duplicated city-name swaps.
8. Link location pages from relevant navigation and service pages.
9. Align website details with business profiles only when access and authorization exist.
10. Verify status, metadata, schema, map links, and mobile contact behavior.

## Rules
- Never invent addresses, service areas, hours, phone numbers, licences, reviews, ratings, or testimonials.
- Do not create pages for cities the business does not serve.
- Never create fake business profiles or suggest fake engagement.
- Maintain consistent verified NAP data.
- Do not claim LocalBusiness schema guarantees a local pack position.

## Examples
- A verified clinic location page should contain the exact public address and real appointment information.
- A service-area page is justified only when the business truly serves that area and can provide useful details.

## Edge Cases
- A service-area business may hide its address in its profile; do not publish it without authorization.
- Multi-location brands need distinct verified location entities and URLs.
- A business without a public storefront should not be described as a walk-in location.

## References
- [Google business representation guidelines](https://support.google.com/business/answer/3038177)
- [LocalBusiness structured data](https://developers.google.com/search/docs/appearance/structured-data/local-business)
