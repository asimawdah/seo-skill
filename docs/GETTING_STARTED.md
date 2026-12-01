# Getting started

SEO Skill is intended to run inside a website source repository through a compatible coding agent. It makes reviewed code changes in that repository; it does not turn a website URL into a fully optimized live site on its own.

## Use the optimizer skill

1. Open the target website's source repository in an Agent Skills-compatible coding agent.
2. Install with `npx skills add asimawdah/seo-skill --skill seo-optimizer -y`, or copy the `skills/seo-optimizer` directory into the agent's configured skill location.
3. Ask: **"Optimize this website for SEO. Implement the improvements directly in the source code, run the tests/build, and verify the rendered pages. Do not generate a report."**
4. Review the diff and validate the changes before deployment.

The main behavior is documented in [SKILL.md](../skills/seo-optimizer/SKILL.md). The root [AGENTS.md](../AGENTS.md) contains the repository-wide implementation contract.

## Optional inspection helper

The Python helper collects bounded, robots-aware observations as JSON for an agent to reason about. It does not create Markdown, PDF, or HTML reports and does not modify the website.

Python 3.11+ is required.

```bash
python -m pip install -e '.[dev]'
seo-skill inspect https://example.com --max-pages 100 --max-depth 3
```

The helper is an internal baseline/verification aid. The coding agent must still inspect and edit the website source repository to implement changes.

## CLI reference

| Option | Default | Description |
|---|---:|---|
| `--max-pages` | `100` | Maximum HTML documents to inspect; accepted range 1–10,000 |
| `--max-depth` | `3` | Internal-link depth; accepted range 0–20 |
| `--timeout` | `15` | Per-request timeout in seconds; accepted range 1–120 |
| `--max-bytes` | `2000000` | Maximum decoded response bytes per URL; accepted range 16 KiB–20 MB |
| `--rate-limit-ms` | `150` | Minimum delay between outbound requests; accepted range 0–10,000 |

The JSON output is a machine interface for an agent, not a final user deliverable. There is intentionally no report-export option.

## Programmatic use

```python
from seoskill.analyzers import analyze
from seoskill.crawler import Crawler

result = Crawler(max_pages=50, max_depth=2).crawl("https://example.com")
observations = analyze(result)
# Use observations to decide which source files to improve and verify.
```

## Exit codes

- `0`: at least one page was inspected.
- `1`: inspection completed without a page (for example, robots disallowed the target).
- `2`: inspection could not start or a fatal input/network error occurred.
