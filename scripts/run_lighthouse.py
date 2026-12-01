#!/usr/bin/env python3
"""Run Lighthouse without leaving a report file in the website repository."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="URL to test")
    parser.add_argument("--categories", default="seo,accessibility,best-practices,performance")
    parser.add_argument("--fail-under", type=float, help="Optional minimum category score from 0 to 1")
    parser.add_argument("--lighthouse-bin", default="lighthouse", help="Lighthouse executable")
    parser.add_argument(
        "--no-sandbox",
        action="store_true",
        help="Disable Chrome's sandbox only in an isolated, trusted CI/container environment",
    )
    args = parser.parse_args()
    target = urlsplit(args.url)
    if target.scheme not in {"http", "https"} or not target.hostname:
        parser.error("url must be an absolute HTTP(S) URL")
    if args.fail_under is not None and not 0 <= args.fail_under <= 1:
        parser.error("--fail-under must be between 0 and 1")
    categories = [part.strip() for part in args.categories.split(",") if part.strip()]
    allowed = {"performance", "accessibility", "best-practices", "seo", "pwa"}
    if not categories or any(item not in allowed for item in categories):
        parser.error("Unsupported category; use performance, accessibility, best-practices, seo, pwa")

    binary = shutil.which(args.lighthouse_bin)
    if not binary:
        print("ERROR: Lighthouse CLI not found. Install it with npm install --global lighthouse.", file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory(prefix="seo-skill-lighthouse-") as temporary:
        output = Path(temporary) / "lighthouse.json"
        chrome_flags = "--headless"
        if args.no_sandbox:
            chrome_flags += " --no-sandbox"
        command = [
            binary, args.url, "--output=json", f"--output-path={output}",
            f"--only-categories={','.join(categories)}",
            f"--chrome-flags={chrome_flags}",
        ]
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        if result.returncode != 0 or not output.is_file():
            if result.stderr:
                print(result.stderr[-4000:], file=sys.stderr)
            return result.returncode or 2
        try:
            payload = json.loads(output.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"ERROR: Could not parse Lighthouse output: {exc}", file=sys.stderr)
            return 2

    scores = {}
    failures = []
    for name in categories:
        category = payload.get("categories", {}).get(name)
        if not category:
            continue
        score = category.get("score")
        scores[name] = score
        if args.fail_under is not None and isinstance(score, (int, float)) and score < args.fail_under:
            failures.append(name)
    print(json.dumps({"url": args.url, "categories": scores, "below_threshold": failures}, ensure_ascii=False))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
