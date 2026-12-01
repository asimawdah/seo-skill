"""URL and network destination checks used before every outbound request."""

from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urlsplit, urlunsplit


class UnsafeURLError(ValueError):
    """Raised when a URL is not safe for the default public-web crawler."""


def validate_url(raw_url: str) -> str:
    """Validate and normalize an HTTP(S) URL, rejecting local/private destinations.

    This is defense in depth for a local CLI. A network service must additionally pin
    connections to validated IPs or enforce outbound network policy to prevent DNS rebinding.
    """
    if not raw_url or len(raw_url) > 4096:
        raise UnsafeURLError("URL is empty or exceeds 4096 characters")
    try:
        parts = urlsplit(raw_url.strip())
        if parts.scheme.lower() not in {"http", "https"}:
            raise UnsafeURLError("Only http:// and https:// URLs are supported")
        if not parts.hostname or parts.username is not None or parts.password is not None:
            raise UnsafeURLError("URL must have a hostname and must not contain credentials")
        port = parts.port
        if port is not None and not 1 <= port <= 65535:
            raise UnsafeURLError("Invalid destination port")
    except ValueError as exc:
        if isinstance(exc, UnsafeURLError):
            raise
        raise UnsafeURLError(f"Invalid URL: {exc}") from exc

    host = parts.hostname.rstrip(".").lower()
    if host in {"localhost", "localhost.localdomain"} or host.endswith(".localhost"):
        raise UnsafeURLError("Localhost destinations are blocked")

    try:
        literal = ipaddress.ip_address(host)
    except ValueError:
        literal = None

    if literal is not None:
        if not _is_public_ip(literal):
            raise UnsafeURLError("Private, loopback, link-local, and reserved IPs are blocked")
    else:
        try:
            addresses = socket.getaddrinfo(host, port or (443 if parts.scheme == "https" else 80))
        except socket.gaierror as exc:
            raise UnsafeURLError(f"Could not resolve hostname: {host}") from exc
        if not addresses:
            raise UnsafeURLError(f"Hostname resolved to no addresses: {host}")
        for address in addresses:
            resolved = ipaddress.ip_address(address[4][0].split("%", 1)[0])
            if not _is_public_ip(resolved):
                raise UnsafeURLError(f"Hostname resolves to a non-public address: {host}")

    # Fragments are client-side only and should not create duplicate crawl targets.
    return urlunsplit((parts.scheme.lower(), parts.netloc, parts.path or "/", parts.query, ""))


def _is_public_ip(address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    return address.is_global and not (
        address.is_private or address.is_loopback or address.is_link_local or address.is_reserved
    )
