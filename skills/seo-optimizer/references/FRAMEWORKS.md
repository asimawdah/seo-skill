# Framework and CMS adaptation

Detect the actual stack before editing. These are investigation paths, not assumptions or mandates.

| Stack | Inspect first | Typical SEO implementation surface |
|---|---|---|
| Next.js App Router | \`app/**/page.*\`, \`layout.*\`, \`generateMetadata\`, route handlers, config | Metadata API, static params, server components, metadata routes |
| Next.js Pages Router | \`pages/**\`, \`_app\`, \`_document\`, \`next.config.*\` | \`next/head\`, SSR/SSG data methods, custom document |
| React + Vite | router, entry point, SSR/prerender setup, HTML template | route-aware head management plus SSR/prerender where justified |
| Remix / React Router | route modules, loaders, root route | route \`meta\`, loaders, server rendering |
| Vue / Nuxt | \`pages/**\`, \`app.vue\`, route rules, server config | \`useSeoMeta\`, \`useHead\`, SSR and route metadata |
| Astro | \`src/pages/**\`, layouts, content collections | frontmatter, shared layouts, static generation |
| Svelte / SvelteKit | \`src/routes/**\`, layouts, \`svelte.config.*\` | route metadata, server loads, prerender settings |
| Angular | router, route data, SSR/hybrid rendering config | title service, meta service, prerender/SSR |
| Static HTML | page templates, build scripts, deployment config | accurate head tags, generated sitemap, redirects |
| WordPress | theme, child theme, SEO plugin, permalink and canonical config | native hooks/templates; avoid duplicate plugin output |
| Other CMS | routing, rendering, metadata and publishing APIs | use the CMS's official extension points |

## Stack-specific safeguards

- Read current framework documentation when APIs/configuration may have changed.
- Reuse the project's existing SEO plugin or metadata layer unless it is clearly broken.
- Do not install a second SEO plugin or head-management library to fix a problem the current stack already supports.
- Preserve route semantics and existing metadata behavior that is correct.
- Do not force an SPA rewrite to SSR just to satisfy a generic checklist; measure crawl/render behavior and choose the smallest supported fix.
