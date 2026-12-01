#!/usr/bin/env python3
"""Query Chrome UX Report (CrUX) real-user field metrics for a URL or origin."""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from urllib.parse import urlsplit

ENDPOINT = "https://chromeuxreport.googleapis.com/v1/records:queryRecord"
METRICS = {
    "largest_contentful_paint",
    "interaction_to_next_paint",
    "cumulative_layout_shift",
    "first_contentful_paint",
    "experimental_time_to_first_byte",
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--origin", help="Origin such as https://example.com")
    target.add_argument("--url", help="Exact page URL")
    parser.add_argument("--form-factor", choices=("all", "PHONE", "DESKTOP", "TABLET"), default="all")
    parser.add_argument("--metrics", default="largest_contentful_paint,interaction_to_next_paint,cumulative_layout_shift,first_contentful_paint")
    parser.add_argument("--timeout", type=int, default=30)
    args = parser.parse_args()

    identifier = args.origin or args.url
    parsed = urlsplit(identifier)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
        parser.error("--origin/--url must be an absolute HTTP(S) URL without credentials")
    if args.origin and (parsed.path not in {"", "/"} or parsed.query or parsed.fragment):
        parser.error("--origin must not include a path, query, or fragment")
    if not 1 <= args.timeout <= 120:
        parser.error("--timeout must be between 1 and 120 seconds")
    metrics = [item.strip() for item in args.metrics.split(",") if item.strip()]
    if not metrics or len(metrics) != len(set(metrics)) or set(metrics) - METRICS:
        parser.error("unsupported or duplicate CrUX metric")
    api_key = os.environ.get("CRUX_API_KEY")
    if not api_key:
        print("ERROR: Set CRUX_API_KEY with a Google Cloud API key enabled for the Chrome UX Report API.", file=sys.stderr)
        return 2

    body = {"metrics": metrics}
    body["origin" if args.origin else "url"] = identifier
    if args.form_factor != "all":
        body["formFactor"] = args.form_factor
    endpoint = ENDPOINT + "?" + urllib.parse.urlencode({"key": api_key})
    request = urllib.request.Request(
        endpoint,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "SEO-Skill/0.1"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=args.timeout) as response:
            payload = json.loads(response.read(10_000_001).decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read(8192).decode("utf-8", errors="replace")
        if exc.code == 404:
            print("No CrUX field record is available for this URL/origin and form factor.", file=sys.stderr)
            return 3
        print(f"ERROR: CrUX API returned HTTP {exc.code}: {detail}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: CrUX request failed: {exc}", file=sys.stderr)
        return 1

    record = payload.get("record") or {}
    parsed_metrics = {}
    for name, value in (record.get("metrics") or {}).items():
        parsed_metrics[name] = {
            "percentiles": value.get("percentiles"),
            "histogram": value.get("histogram"),
        }
    result = {
        "source": "chrome_user_experience_report_field_data",
        "identifier_type": "origin" if args.origin else "url",
        "identifier": identifier,
        "form_factor": args.form_factor,
        "collection_period": record.get("collectionPeriod"),
        "metrics": parsed_metrics,
        "measurement_type": "aggregated_real_user_field_data",
        "limitations": [
            "CrUX is a rolling real-user dataset; not every page or origin has sufficient data.",
            "Field metrics are aggregated and may not represent a specific user's experience.",
            "Use Lighthouse separately for repeatable synthetic diagnosis.",
        ],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
