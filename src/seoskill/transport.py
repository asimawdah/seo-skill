"""HTTPX transport that connects only to IP addresses validated for each URL."""

from __future__ import annotations

import ipaddress
from collections.abc import Iterable, Iterator
from threading import RLock
from time import monotonic
from urllib.parse import urlsplit

import httpcore
import httpx


def _host_key(host: str | bytes) -> str:
    if isinstance(host, bytes):
        host = host.decode("ascii")
    normalized = host.rstrip(".").lower()
    try:
        return ipaddress.ip_address(normalized).compressed
    except ValueError:
        return normalized.encode("idna").decode("ascii")


class PinnedNetworkBackend(httpcore.SyncBackend):
    """Resolve HTTP origins only through a previously validated IP pin."""

    def __init__(self, backend: httpcore.NetworkBackend | None = None) -> None:
        self._backend = backend or httpcore.SyncBackend()
        self._pins: dict[tuple[str, int], tuple[str, ...]] = {}
        self._lock = RLock()

    def pin(self, host: str, port: int, addresses: tuple[str, ...]) -> None:
        validated: list[str] = []
        for raw_address in addresses:
            try:
                address = ipaddress.ip_address(raw_address)
            except ValueError as exc:
                raise ValueError("A pinned destination must be an IP address") from exc
            if not address.is_global or (
                address.is_private
                or address.is_loopback
                or address.is_link_local
                or address.is_reserved
            ):
                raise ValueError("Only public IP addresses may be pinned")
            if address.compressed not in validated:
                validated.append(address.compressed)
        if not validated:
            raise ValueError("At least one validated IP address is required")
        with self._lock:
            self._pins[(_host_key(host), port)] = tuple(validated)

    def connect_tcp(
        self,
        host: str,
        port: int,
        timeout: float | None = None,
        local_address: str | None = None,
        socket_options: Iterable[
            tuple[int, int, int]
            | tuple[int, int, bytes | bytearray]
            | tuple[int, int, None, int]
        ]
        | None = None,
    ) -> httpcore.NetworkStream:
        with self._lock:
            addresses = self._pins.get((_host_key(host), port))
        if not addresses:
            raise httpcore.ConnectError(
                f"No validated IP address is pinned for {host}:{port}"
            )
        # The HTTPCore origin remains the original hostname. Only the TCP dial
        # target changes, so HTTP Host and TLS SNI/certificate verification keep
        # using the requested hostname. Try a few validated addresses within
        # the original connection timeout (for example, IPv6 then IPv4).
        deadline = monotonic() + timeout if timeout is not None else None
        last_error: Exception | None = None
        for address in addresses[:4]:
            attempt_timeout = timeout
            if deadline is not None:
                attempt_timeout = max(0.0, deadline - monotonic())
                if attempt_timeout <= 0:
                    break
            try:
                return self._backend.connect_tcp(
                    address,
                    port,
                    timeout=attempt_timeout,
                    local_address=local_address,
                    socket_options=socket_options,
                )
            except (httpcore.NetworkError, httpcore.TimeoutException) as exc:
                last_error = exc
        if last_error is not None:
            raise last_error
        raise httpcore.ConnectError(
            f"No validated IP address could be connected for {host}:{port}"
        )


class _ResponseStream(httpx.SyncByteStream):
    def __init__(self, stream: httpcore.SyncByteStream) -> None:
        self._stream = stream

    def __iter__(self) -> Iterator[bytes]:
        try:
            yield from self._stream
        except httpcore.TimeoutException as exc:
            raise httpx.TimeoutException(str(exc)) from exc
        except httpcore.NetworkError as exc:
            raise httpx.NetworkError(str(exc)) from exc
        except httpcore.ProtocolError as exc:
            raise httpx.ProtocolError(str(exc)) from exc

    def close(self) -> None:
        self._stream.close()


class PinnedHTTPTransport(httpx.BaseTransport):
    """HTTP/1.1 transport that pins each origin to its validated DNS result."""

    def __init__(self, backend: httpcore.NetworkBackend | None = None) -> None:
        self._backend = PinnedNetworkBackend(backend)
        self._pool = httpcore.ConnectionPool(
            max_connections=4,
            max_keepalive_connections=2,
            http1=True,
            http2=False,
            network_backend=self._backend,
        )

    def pin_url(self, url: str, addresses: tuple[str, ...]) -> None:
        parts = urlsplit(url)
        if not parts.hostname or parts.scheme.lower() not in {"http", "https"}:
            raise ValueError("Only absolute HTTP(S) URLs can be pinned")
        port = parts.port or (443 if parts.scheme.lower() == "https" else 80)
        self._backend.pin(parts.hostname, port, addresses)

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        core_request = httpcore.Request(
            method=request.method,
            url=httpcore.URL(
                scheme=request.url.raw_scheme,
                host=request.url.raw_host,
                port=request.url.port,
                target=request.url.raw_path,
            ),
            headers=request.headers.raw,
            content=request.stream,
            extensions=request.extensions,
        )
        try:
            response = self._pool.handle_request(core_request)
        except httpcore.TimeoutException as exc:
            raise httpx.TimeoutException(str(exc)) from exc
        except httpcore.NetworkError as exc:
            raise httpx.NetworkError(str(exc)) from exc
        except httpcore.ProtocolError as exc:
            raise httpx.ProtocolError(str(exc)) from exc
        except httpcore.UnsupportedProtocol as exc:
            raise httpx.UnsupportedProtocol(str(exc)) from exc
        return httpx.Response(
            status_code=response.status,
            headers=response.headers,
            stream=_ResponseStream(response.stream),
            extensions=response.extensions,
            request=request,
        )

    def close(self) -> None:
        self._pool.close()
