# Contributing

Contributions are welcome. Please discuss substantial architectural changes in an issue before opening a large pull request.

## Development setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

## Quality checks

```bash
ruff check .
mypy src
pytest --cov=seoskill --cov-report=term-missing
python -m build
```

## Engineering expectations

- Keep the core independent of LLM providers and paid APIs.
- New checks must be evidence-based, documented, and covered by tests.
- Do not turn heuristics into claims about guaranteed rankings or indexing.
- Network-facing code must have explicit timeouts, response limits, redirect handling, and security review.
- Preserve the default robots policy and bounded crawl behavior.
- Avoid sending page data to third parties without an explicit opt-in integration.
- Add stable finding codes; do not silently change their meaning.
- Update CLI and methodology docs when behavior changes.
- Add or update tests for success, malformed input, and failure paths.

## Pull requests

A good pull request includes the motivation, design notes, security implications, test evidence, documentation changes, and any known limitations. Keep commits focused and descriptive.
