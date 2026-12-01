# Security Policy

## Supported versions

The project is in alpha. Security fixes are made against the latest commit on `main`; there are no supported release branches yet.

## Reporting a vulnerability

Do not open a public issue for an exploitable security problem. Use GitHub's **Report a vulnerability** flow for this repository. Include the affected version or commit, a concise impact description, and reproducible steps. Avoid including real customer data or secrets.

## Security boundaries

SEO Skill performs outbound requests to URLs supplied by the operator and links discovered on those sites. Use it only for public websites you own or are authorized to assess.

Current safeguards include:

- Only HTTP and HTTPS URLs are accepted; URL credentials are rejected.
- Localhost, private, loopback, link-local, reserved, and non-global IP addresses are rejected after DNS resolution.
- Each redirect is validated and cross-site redirects are not followed.
- Crawling is restricted to the exact initial hostname. Cross-host redirects are refused; start the audit from the site's intended canonical hostname.
- Automatic redirect following and ambient environment proxy settings are disabled.
- Request timeouts, response byte limits, page limits, depth limits, pending frontier size, and a per-request delay are configurable and bounded by the CLI.
- Sitemap expansion is capped per crawl frontier; duplicate URLs are coalesced before they can consume queue capacity.
- `robots.txt` is enforced by default. If it cannot be read reliably, the crawler pauses rather than assuming permission.
- XML DTD/entity declarations are rejected before sitemap parsing.
- Static internal-link validation resolves targets and rejects paths that escape the selected build directory.
- Lighthouse runs with Chrome's sandbox enabled by default; disabling it requires an explicit `--no-sandbox` opt-in.

### Important limitation: DNS rebinding

The CLI checks resolved IP addresses before requesting a URL, but a normal HTTP client can perform a second DNS lookup when opening the socket. This leaves a time-of-check/time-of-use gap against a malicious DNS-rebinding host. The CLI is a local audit tool, not a hardened multi-tenant crawling service. Do not expose it as an unrestricted URL-fetching API. A hosted deployment must enforce egress policy at the network layer or use a transport that pins the connection to the exact validated IP while preserving the original host for TLS and HTTP. See the [OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html).

## Safe operation

- Run audits from a network environment that can only reach approved destinations.
- Keep crawl limits conservative for large or fragile sites.
- Never treat a crawl as permission to access authenticated, private, or rate-limited content.
- Review report contents before sharing them; URLs and page text can contain confidential information.
- Do not run generated shell commands or code suggestions without review.
