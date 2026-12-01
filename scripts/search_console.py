#!/usr/bin/env python3
"""Read-only Google Search Console Search Analytics query client."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

API_BASE = "https://www.googleapis.com/webmasters/v3/sites"
READ_ONLY_SCOPE = "https://www.googleapis.com/auth/webmasters.readonly"
DIMENSIONS = {"country", "device", "page", "query", "date", "searchAppearance"}
SEARCH_TYPES = {"web", "image", "video", "news", "discover", "googleNews", "byPage", "byProperty"}
FILTER_OPERATORS = {"contains", "notContains", "equals", "notEquals", "includingRegex", "excludingRegex"}


def parse_date(value: str) -> dt.date:
    try:
        return dt.date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("date must use YYYY-MM-DD") from exc


def parse_filter(value: str) -> dict[str, str]:
    parts = value.split(":", 2)
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("filter must use DIMENSION:OPERATOR:EXPRESSION")
    dimension, operator, expression = (part.strip() for part in parts)
    if dimension not in DIMENSIONS:
        raise argparse.ArgumentTypeError(f"unsupported filter dimension: {dimension}")
    if operator not in FILTER_OPERATORS:
        raise argparse.ArgumentTypeError(f"unsupported filter operator: {operator}")
    if not expression:
        raise argparse.ArgumentTypeError("filter expression cannot be empty")
    return {"dimension": dimension, "operator": operator, "expression": expression}


def request_token() -> str:
    try:
        import google.auth
        from google.auth.transport.requests import Request
    except ImportError as exc:
        raise RuntimeError(
            "Google auth support is optional. Install it with: python -m pip install '.[google]'"
        ) from exc
    try:
        credentials, _ = google.auth.default(scopes=[READ_ONLY_SCOPE])
        if not credentials.valid:
            credentials.refresh(Request())
        if not credentials.token:
            raise RuntimeError("Application Default Credentials returned no access token")
        return str(credentials.token)
    except Exception as exc:
        raise RuntimeError(f"Could not authenticate with Google Application Default Credentials: {type(exc).__name__}: {exc}") from exc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", required=True, help="Search Console property URL or sc-domain:example.com")
    parser.add_argument("--start-date", required=True, type=parse_date, help="Start date (YYYY-MM-DD, Pacific Time)")
    parser.add_argument("--end-date", required=True, type=parse_date, help="End date (YYYY-MM-DD, Pacific Time)")
    parser.add_argument("--dimensions", default="query,page", help="Comma-separated dimensions: query,page,country,device,date,searchAppearance")
    parser.add_argument("--search-type", default="web", choices=sorted(SEARCH_TYPES), help="Search type (default: web)")
    parser.add_argument("--filter", action="append", type=parse_filter, default=[], help="DIMENSION:OPERATOR:EXPRESSION; repeatable")
    parser.add_argument("--row-limit", type=int, default=1000, help="Maximum rows (1-25000; default 1000)")
    parser.add_argument("--start-row", type=int, default=0, help="Zero-based row offset")
    parser.add_argument("--timeout", type=int, default=30, help="HTTP timeout seconds")
    args = parser.parse_args()

    if args.start_date > args.end_date:
        parser.error("--start-date cannot be after --end-date")
    if not 1 <= args.row_limit <= 25_000:
        parser.error("--row-limit must be between 1 and 25000")
    if args.start_row < 0:
        parser.error("--start-row cannot be negative")
    if not 1 <= args.timeout <= 120:
        parser.error("--timeout must be between 1 and 120 seconds")
    site = args.site.strip()
    if not site or len(site) > 2048:
        parser.error("--site must be a non-empty Search Console property identifier")

    dimensions = [item.strip() for item in args.dimensions.split(",") if item.strip()]
    if len(dimensions) != len(set(dimensions)):
        parser.error("--dimensions must not contain duplicates")
    unknown = sorted(set(dimensions) - DIMENSIONS)
    if unknown:
        parser.error(f"unsupported dimensions: {', '.join(unknown)}")

    body = {
        "startDate": args.start_date.isoformat(),
        "endDate": args.end_date.isoformat(),
        "dimensions": dimensions,
        "type": args.search_type,
        "rowLimit": args.row_limit,
        "startRow": args.start_row,
    }
    if args.filter:
        body["dimensionFilterGroups"] = [{"groupType": "and", "filters": args.filter}]

    try:
        token = request_token()
        site_path = urllib.parse.quote(site, safe="")
        endpoint = f"{API_BASE}/{site_path}/searchAnalytics/query"
        request = urllib.request.Request(
            endpoint,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "SEO-Skill/0.1",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=args.timeout) as response:
            payload = json.loads(response.read(8_000_001).decode("utf-8"))
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except urllib.error.HTTPError as exc:
        detail = exc.read(8192).decode("utf-8", errors="replace")
        print(f"ERROR: Search Console API returned HTTP {exc.code}: {detail}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: Search Console request failed: {exc}", file=sys.stderr)
        return 1

    rows = payload.get("rows", [])
    result = {
        "source": "google_search_console_search_analytics",
        "property": site,
        "date_range_pacific_time": {
            "start": args.start_date.isoformat(),
            "end": args.end_date.isoformat(),
        },
        "search_type": args.search_type,
        "dimensions": dimensions,
        "start_row": args.start_row,
        "requested_row_limit": args.row_limit,
        "returned_rows": len(rows),
        "rows": rows,
        "limitations": [
            "Search Console returns top rows and does not guarantee every data row.",
            "Some queries are anonymized or omitted; returned rows may not sum to chart totals.",
            "Recent data can be incomplete. Compare equivalent finalized date ranges.",
        ],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
