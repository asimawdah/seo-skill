# Privacy

SEO Skill is an agent skill plus a local inspection helper in this release.

- It does not have accounts, hosted processing, telemetry, or a default AI provider.
- The optional crawler sends ordinary HTTP requests to the target website and URLs discovered on that same host.
- The helper does not submit page contents to SEO Skill servers or third-party model APIs.
- Structured observation JSON is printed to standard output for an agent or local process. No report file is created automatically.
- A coding agent may read and modify the website repository. Any agent platform may have its own data-handling policy; review that platform's settings before sharing private source code or customer data.
- Optional integrations are planned. Any integration that transmits crawl or site data to another service must be opt-in, document the data sent, identify the destination, and provide credential-handling guidance before activation.
