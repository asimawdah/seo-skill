# Privacy

SEO Skill is a local command-line application in this release.

- It does not have telemetry, accounts, hosted processing, or a default AI provider.
- It sends ordinary HTTP requests to the target website and URLs discovered during a crawl.
- It does not submit page contents to SEO Skill servers or third-party model APIs.
- It writes a report only when the operator chooses an output path; otherwise, it prints to standard output.
- Reports may contain URLs, metadata, excerpts of observed values, and operational details. Treat them as potentially sensitive.

Optional integrations are planned. Any integration that transmits crawl data to another service must be opt-in, document the data sent, identify the destination, and provide credential-handling guidance before activation.
