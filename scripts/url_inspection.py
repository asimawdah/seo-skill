#!/usr/bin/env python3
"""Read-only Google Search Console URL Inspection API client for indexed-version data."""
from __future__ import annotations
import argparse
import json
import sys
import urllib.error
import urllib.request
from urllib.parse import urlsplit

SCOPE = "https://www.googleapis.com/auth/webmasters.readonly"
ENDPOINT = "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect"

def request_token() -> str:
    try:
        import google.auth
        from google.auth.transport.requests import Request
    except ImportError as exc:
        raise RuntimeError("Install optional Google auth support with python -m pip install '.[google]'") from exc
    try:
        credentials, _ = google.auth.default(scopes=[SCOPE])
        if not credentials.valid:
            credentials.refresh(Request())
        if not credentials.token:
            raise RuntimeError("Application Default Credentials returned no access token")
        return str(credentials.token)
    except Exception as exc:
        raise RuntimeError(f"Could not authenticate with Google Application Default Credentials: {type(exc).__name__}: {exc}") from exc

def belongs_to_property(inspection_url: str, site_url: str) -> bool:
    target = urlsplit(inspection_url)
    if target.scheme not in {"http", "https"} or not target.hostname or target.username or target.password or target.fragment:
        return False
    if site_url.startswith("sc-domain:"):
        domain = site_url.removeprefix("sc-domain:").strip(".").lower()
        host = target.hostname.lower()
        return bool(domain) and (host == domain or host.endswith("." + domain))
    prop = urlsplit(site_url)
    if prop.scheme not in {"http", "https"} or not prop.hostname:
        return False
    if (target.scheme.lower(), target.hostname.lower(), target.port) != (prop.scheme.lower(), prop.hostname.lower(), prop.port):
        return False
    prefix = prop.path or "/"
    if not prefix.endswith("/"):
        prefix += "/"
    path = target.path or "/"
    return path == prefix[:-1] or path.startswith(prefix)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, help="Fully-qualified URL to inspect")
    parser.add_argument("--site", required=True, help="URL-prefix property or sc-domain:example.com")
    parser.add_argument("--language", default="en-US", help="Issue message language, BCP-47")
    parser.add_argument("--timeout", type=int, default=30)
    args = parser.parse_args()
    if not belongs_to_property(args.url, args.site):
        parser.error("--url must be a valid HTTP(S) URL within the configured Search Console property")
    if not args.language or len(args.language) > 35:
        parser.error("--language must be a BCP-47 language tag")
    if not 1 <= args.timeout <= 120:
        parser.error("--timeout must be between 1 and 120 seconds")
    try:
        token = request_token()
        body = {"inspectionUrl": args.url, "siteUrl": args.site, "languageCode": args.language}
        request = urllib.request.Request(
            ENDPOINT, data=json.dumps(body).encode("utf-8"),
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                     "Accept": "application/json", "User-Agent": "SEO-Skill/0.1"}, method="POST")
        with urllib.request.urlopen(request, timeout=args.timeout) as response:
            payload = json.loads(response.read(8_000_001).decode("utf-8"))
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except urllib.error.HTTPError as exc:
        print(f"ERROR: URL Inspection API returned HTTP {exc.code}: {exc.read(8192).decode('utf-8', errors='replace')}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: URL Inspection request failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({
        "source": "google_search_console_url_inspection", "inspection_url": args.url,
        "property": args.site, "inspection_version": "indexed_version",
        "result": payload.get("inspectionResult") or {},
        "limitations": [
            "This API reports Google's indexed version, not a live test of the current deployed page.",
            "Use HTTP, browser rendering, and Lighthouse checks separately for the current live version.",
            "An indexed status does not guarantee ranking or continued inclusion in search results."
        ],
    }, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
