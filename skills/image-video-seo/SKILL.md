---
name: image-video-seo
description: Optimize images and video for discoverability, accessibility, search previews, loading performance, and media sitemap support. Use for media-heavy websites or image/video search visibility.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# Image and Video SEO

## Use When
- Improving image/video discovery, media metadata, alt text, responsive images, thumbnails, or media sitemaps.
- Fixing heavy media and layout shifts or improving media-rich product/article pages.
- Making video understandable through captions, transcripts, and visible page context.

## Don't Use When
- The media is unavailable or its subject cannot be verified.
- The user wants misleading alt text or hidden keyword stuffing.
- The change would degrade image quality solely for a score.

## Workflow
1. Inventory important media, page context, file dimensions, formats, and loading behavior.
2. Identify informative versus decorative images based on page meaning.
3. Add concise, factual alt text for informative images; keep decorative images with empty alt.
4. Use descriptive filenames when assets are created or renamed without breaking URLs.
5. Generate responsive sources and dimensions using the existing image pipeline.
6. Reserve image/video dimensions or aspect ratios to reduce layout shift.
7. Identify the actual above-the-fold/LCP image and prioritize it; lazy-load lower-page media.
8. For video, add visible context, captions/transcripts where appropriate, poster thumbnails, and accurate metadata.
9. Add image/video sitemap extensions only when useful and supported by the content model.
10. Verify media URLs, accessibility, mobile display, and loading measurements.

## Rules
- Alt text describes the image in context; it is not a keyword field.
- Do not add alt text to every decorative image.
- Do not lazy-load the actual LCP image.
- Use original/licensed media and truthful captions.
- Never claim a video is live, downloadable, subtitled, or regionally available without proof.
- Do not add video markup for videos not prominently available on the page.

## Examples
- A product image alternative should identify the actual visible model/variant.
- A decorative background illustration should use CSS or empty alt, not keyword text.

## Edge Cases
- Complex diagrams may need short alt plus a detailed adjacent text explanation.
- Galleries need unique alternatives for materially different views.
- Third-party embeds require attention to titles, transcripts, and licensing.

## References
- [Google image SEO](https://developers.google.com/search/docs/appearance/google-images)
- [Google video SEO](https://developers.google.com/search/docs/appearance/video)
- [web.dev image performance](https://web.dev/learn/images/)
