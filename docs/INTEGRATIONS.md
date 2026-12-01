# Integrations and extension points

The core intentionally has no mandatory AI provider, browser automation, analytics account, or paid SEO API.

## Planned integration contracts

| Integration | Purpose | Data boundary |
|---|---|---|
| Browser renderer / Chrome DevTools | Inspect rendered routes, DOM, links, console, and live Lighthouse SEO signals | Local browser process; explicit page/time limits; optional integration |
| Lighthouse / CrUX | Add lab and field performance evidence | Keep synthetic lab and field metrics distinct during implementation validation |
| Search Console | Query search performance and indexing data | User-owned OAuth credentials; read-only by default |
| Analytics | Add engagement and conversion context | Explicit property selection and read-only scopes |
| LLM providers | Explain evidence and draft fixes | Explicit opt-in, provider-neutral adapter, send only selected evidence |
| CMS adapters | Implement page and metadata changes | Human approval, diff preview, backup, rollback, no unattended publishing |

## Contribution requirements

New adapters should be optional extras, avoid importing provider SDKs from core modules, document permissions and data transfers, have mock-based tests, and degrade cleanly when configuration is absent. Prefer live browser evidence when available, but keep the workflow able to fall back to source inspection, local builds, and direct HTTP checks. Never claim a Lighthouse score proves rankings or that an audit alone completes the user's optimization task. Never pass secrets or full crawl datasets to a provider unless the user explicitly configures that behavior.
