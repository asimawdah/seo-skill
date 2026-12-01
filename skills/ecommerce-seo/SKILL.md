---
name: ecommerce-seo
description: Optimize ecommerce category, product, variant, and faceted navigation pages, including Product structured data, feeds, inventory, and internal discovery. Use for online stores and marketplaces.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# Ecommerce SEO

## Use When
- Optimizing a store, marketplace, catalogue, category, or product detail route.
- Managing variants, filters, pagination, inventory, prices, merchant listings, or product feeds.
- Resolving duplicate product URLs or missing product data in search.

## Don't Use When
- The site does not sell or list products.
- Price, availability, condition, shipping, or variants are not verified.
- The user asks to invent reviews, sales volume, discounts, or stock scarcity.

## Workflow
1. Inspect product data, variant IDs, category taxonomy, filters, inventory, price, currency, and route generation.
2. Define canonical and indexability policy for products, variants, filters, sort URLs, and pagination.
3. Ensure category/product routes are directly accessible and internally linked.
4. Implement unique metadata from verified product attributes.
5. Add category and product details that genuinely help shopping decisions.
6. Keep meaningful variants crawlable where the route/canonical strategy supports them.
7. Add Product, Offer, and BreadcrumbList markup only when displayed data supports it.
8. Handle out-of-stock/discontinued products deliberately; preserve useful pages and alternatives.
9. Validate product feeds and page data consistency where a feed exists.
10. Check mobile shopping UX, images, speed, pagination, filters, and broken products.
11. Test metadata, prices/currency, availability, variants, and sitemap inclusion.

## Rules
- Never fabricate prices, stock, ratings, reviews, discounts, shipping, or returns.
- Do not index every filter/sort combination by default.
- Do not canonicalize materially different products to one URL.
- Keep page facts consistent across visible UI, JSON-LD, and feeds.
- Avoid thin category pages and duplicate generated content.
- Do not promise rich product results or Merchant Center approval.

## Examples
- Product Offer price must match the current visible price and ISO currency.
- A low-value filter URL may be excluded while its core category remains discoverable.

## Edge Cases
- Variants with distinct identifiers, images, or intent need explicit handling.
- Out-of-stock products may remain useful; do not automatically delete them.
- Market-specific prices require localized URLs or deliberate market rules.

## References
- [Google ecommerce SEO guidance](https://developers.google.com/search/docs/specialty/ecommerce)
- [Product structured data](https://developers.google.com/search/docs/appearance/structured-data/product)
- [Google Merchant Center](https://support.google.com/merchants/)
