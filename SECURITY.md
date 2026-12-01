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

### DNS rebinding and connection pinning

The default crawler transport closes the DNS-rebinding time-of-check/time-of-use gap:

- URL validation resolves the hostname and rejects the request if any returned address is non-public.
- The validated IP addresses are passed to a custom HTTPX/HTTPCore network backend. The TCP connection is dialed to one of those exact IPs; it does not resolve the hostname again.
- The original URL hostname remains the HTTP origin, preserving the `Host` header, TLS SNI, and certificate hostname verification.
- Every redirect hop is resolved, checked, and pinned independently before it is requested.
- The transport tries at most four validated addresses within the original connection timeout.

The `Crawler(transport=...)` override is an explicit trusted transport injection and bypasses the built-in pinning backend. Callers that supply a custom network transport must provide equivalent destination validation and connection pinning. Hosted deployments should also use network-level egress restrictions as defense in depth. See the [OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html).

## Safe operation

- Run audits from a network environment that can only reach approved destinations.
- Keep crawl limits conservative for large or fragile sites.
- Never treat a crawl as permission to access authenticated, private, or rate-limited content.
- Review report contents before sharing them; URLs and page text can contain confidential information.
- Do not run generated shell commands or code suggestions without review.
