---
name: accessibility-web
description: Improve semantic HTML, keyboard navigation, accessible names, image alternatives, contrast, focus states, and WCAG-aligned user experience. Use when SEO changes affect page semantics or accessibility.
license: MIT
metadata:
  author: Asim Awdah
  version: "1.0.0"
---

# Web Accessibility Engineering

## Use When
- SEO work changes headings, navigation, forms, images, dialogs, or interactive components.
- The site has poor semantic structure, missing accessible names, keyboard barriers, or unreadable content.
- Improving user experience and machine-readable meaning of page structure.

## Don't Use When
- A score-only fix would remove useful information or functionality.
- Automated checks are treated as proof of full accessibility conformance.
- Image meaning cannot be verified.

## Workflow
1. Inspect semantic landmarks, heading outline, language declaration, controls, links, forms, images, and focus order.
2. Use Lighthouse accessibility and axe/browser tools when available, then manually test keyboard and assistive technology behavior.
3. Use correct native HTML elements before adding ARIA roles or properties.
4. Give interactive elements visible labels and accessible names.
5. Add factual alt text for informative images and empty alt for decorative images.
6. Preserve logical headings, landmarks, lists, tables, captions, and document language.
7. Ensure focus is visible, dialogs manage focus, and controls are usable with keyboard.
8. Check contrast and zoom/reflow at mobile sizes.
9. Add regression tests for reusable components and re-run automated and manual checks.
10. Confirm changes preserve content, conversion flows, and design intent.

## Rules
- Accessibility improves usability and semantic clarity; do not describe an accessibility score as a direct ranking factor.
- ARIA does not replace correct native HTML semantics.
- Do not assign meaningful alt text to decorative images just to insert keywords.
- Do not hide focus indicators or remove visible labels to preserve appearance.
- Automated Lighthouse/axe results do not prove WCAG conformance by themselves.

## Examples
- Replace clickable div navigation with an anchor or button according to the action semantics.
- Add an explicit label to a search input and keep its visible purpose clear.

## Edge Cases
- Custom widgets require keyboard, focus, and screen-reader testing beyond static markup.
- Complex charts need a textual equivalent or data table.
- RTL layouts and bidirectional text need explicit testing, not just a language attribute.

## References
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
- [WAI tutorials](https://www.w3.org/WAI/tutorials/)
- [Lighthouse accessibility](https://developer.chrome.com/docs/lighthouse/accessibility/)
