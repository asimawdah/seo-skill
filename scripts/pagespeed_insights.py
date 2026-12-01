#!/usr/bin/env python3
"""Query Google PageSpeed Insights for lab Lighthouse measurements."""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from urllib.parse import urlsplit

ENDPOINT = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
ALLOWED_CATEGORIES = {"performance", "accessibility", "best-practices", "seo", "pwa"}
AUDIT_IDS = (
    "first-contentful-paint",
    "largest-contentful-paint",
    "speed-index",
    "total-blocking-time",
    "cumulative-layout-shift",
    "interactive",
)


def valid_http_url(value: str) -> bool:
    parsed = urlsplit(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.hostname) and not parsed.username and not parsed.password


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="Public page URL to measure")
    parser.add_argument("--strategy", choices=("mobile", "desktop"), default="mobile")
    parser.add_argument("--categories", default="performance,accessibility,best-practices,seo")
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()
    if not valid_http_url(args.url):
        parser.error("url must be an absolute HTTP(S) URL without embedded credentials")
    if not 10 <= args.timeout <= 180:
        parser.error("--timeout must be between 10 and 180 seconds")
    categories = [item.strip() for item in args.categories.split(",") if item.strip()]
    if not categories or len(categories) != len(set(categories)) or set(categories) - ALLOWED_CATEGORIES:
        parser.error("categories must be unique values from performance,accessibility,best-practices,seo,pwa")

    params: list[tuple[str, str]] = [("url", args.url), ("strategy", args.strategy)]
    params.extend(("category", item) for item in categories)
    api_key = os.environ.get("PAGESPEED_API_KEY")
    if api_key:
        params.append(("key", api_key))
    endpoint = ENDPOINT + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(endpoint, headers={"Accept": "application/json", "User-Agent": "SEO-Skill/0.1"})
    try:
        with urllib.request.urlopen(request, timeout=args.timeout) as response:
            payload = json.loads(response.read(15_000_001).decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read(8192).decode("utf-8", errors="replace")
        print(f"ERROR: PageSpeed Insights returned HTTP {exc.code}: {detail}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: PageSpeed Insights request failed: {exc}", file=sys.stderr)
        return 1

    lighthouse = payload.get("lighthouseResult") or {}
    category_scores = {}
    for name in categories:
        item = (lighthouse.get("categories") or {}).get(name)
        if item:
            category_scores[name] = item.get("score")
    audits = lighthouse.get("audits") or {}
    metrics = {}
    for audit_id in AUDIT_IDS:
        audit = audits.get(audit_id)
        if audit:
            metrics[audit_id] = {
                "display_value": audit.get("displayValue"),
                "numeric_value": audit.get("numericValue"),
                "numeric_unit": audit.get("numericUnit"),
                "score": audit.get("score"),
            }
    result = {
        "source": "pagespeed_insights_lighthouse_lab",
        "url": args.url,
        "strategy": args.strategy,
        "lighthouse_version": lighthouse.get("lighthouseVersion"),
        "categories": category_scores,
        "lab_metrics": metrics,
        "measurement_type": "synthetic_lighthouse_lab",
        "limitations": [
            "These are controlled lab measurements, not real-user field Core Web Vitals.",
            "Use the CrUX API tool separately for real-user field data when the page/origin has sufficient Chrome usage.",
            "A Lighthouse category score does not predict search ranking.",
        ],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
