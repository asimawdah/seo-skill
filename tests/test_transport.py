import socket

import httpcore
import httpx
import pytest

import seoskill.safety as safety_module
from seoskill.safety import validate_url_and_resolve
from seoskill.transport import PinnedHTTPTransport


class RecordingStream(httpcore.NetworkStream):
    def __init__(self) -> None:
        self._response = bytearray(
            b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\nOK"
        )
        self.request_bytes = bytearray()
        self.server_hostname: str | None = None

    def read(self, max_bytes: int, timeout: float | None = None) -> bytes:
        chunk = bytes(self._response[:max_bytes])
        del self._response[:max_bytes]
        return chunk

    def write(self, buffer: bytes, timeout: float | None = None) -> None:
        self.request_bytes.extend(buffer)

    def close(self) -> None:
        return None

    def start_tls(
        self,
        ssl_context,
        server_hostname: str | None = None,
        timeout: float | None = None,
    ) -> httpcore.NetworkStream:
        self.server_hostname = server_hostname
        return self

    def get_extra_info(self, info: str):
        return None


class RecordingBackend(httpcore.SyncBackend):
    def __init__(self) -> None:
        self.connected_host: str | None = None
        self.connected_port: int | None = None
        self.stream = RecordingStream()

    def connect_tcp(
        self,
        host: str,
        port: int,
        timeout: float | None = None,
        local_address: str | None = None,
        socket_options=None,
    ) -> httpcore.NetworkStream:
        self.connected_host = host
        self.connected_port = port
        return self.stream


def test_transport_dials_pinned_ip_and_preserves_tls_sni_and_host() -> None:
    backend = RecordingBackend()
    transport = PinnedHTTPTransport(backend=backend)
    transport.pin_url("https://Example.com/products?q=1", ("93.184.216.34",))

    with httpx.Client(transport=transport, trust_env=False) as client:
        response = client.get("https://example.com/products?q=1")

    assert response.status_code == 200
    assert response.text == "OK"
    assert backend.connected_host == "93.184.216.34"
    assert backend.connected_port == 443
    assert backend.stream.server_hostname == "example.com"
    assert b"Host: example.com" in backend.stream.request_bytes


def test_dns_rebinding_cannot_change_the_connected_ip(monkeypatch: pytest.MonkeyPatch) -> None:
    dns_lookups: list[str] = []

    def fake_getaddrinfo(host: str, port: int, **kwargs: object) -> list[tuple[object, ...]]:
        dns_lookups.append(host)
        if host != "rebinding.example":
            raise AssertionError(f"Unexpected DNS lookup for {host}")
        if len(dns_lookups) == 1:
            return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", port))]
        # A second hostname lookup would now return a private address.
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", port))]

    monkeypatch.setattr(safety_module.socket, "getaddrinfo", fake_getaddrinfo)
    normalized, addresses = validate_url_and_resolve("https://rebinding.example/secret")

    backend = RecordingBackend()
    transport = PinnedHTTPTransport(backend=backend)
    transport.pin_url(normalized, addresses)
    with httpx.Client(transport=transport, trust_env=False) as client:
        response = client.get(normalized)

    assert response.status_code == 200
    assert dns_lookups == ["rebinding.example"]
    assert backend.connected_host == "93.184.216.34"
    assert backend.stream.server_hostname == "rebinding.example"
    assert b"Host: rebinding.example" in backend.stream.request_bytes


def test_transport_falls_back_only_to_another_validated_address() -> None:
    class FallbackBackend(RecordingBackend):
        def __init__(self) -> None:
            super().__init__()
            self.attempted_hosts: list[str] = []

        def connect_tcp(
            self,
            host: str,
            port: int,
            timeout: float | None = None,
            local_address: str | None = None,
            socket_options=None,
        ) -> httpcore.NetworkStream:
            self.attempted_hosts.append(host)
            if host == "93.184.216.34":
                raise httpcore.ConnectError("first validated address is unavailable")
            return super().connect_tcp(host, port, timeout, local_address, socket_options)

    backend = FallbackBackend()
    transport = PinnedHTTPTransport(backend=backend)
    transport.pin_url(
        "https://example.com/",
        ("93.184.216.34", "8.8.8.8"),
    )

    with httpx.Client(transport=transport, trust_env=False) as client:
        response = client.get("https://example.com/")

    assert response.status_code == 200
    assert backend.attempted_hosts == ["93.184.216.34", "8.8.8.8"]
    assert backend.connected_host == "8.8.8.8"


def test_transport_refuses_unpinned_origins() -> None:
    backend = RecordingBackend()
    transport = PinnedHTTPTransport(backend=backend)

    with httpx.Client(transport=transport, trust_env=False) as client:
        with pytest.raises(httpx.NetworkError, match="No validated IP address"):
            client.get("https://not-pinned.example/")

    assert backend.connected_host is None


def test_transport_rejects_private_pins() -> None:
    transport = PinnedHTTPTransport(backend=RecordingBackend())
    with pytest.raises(ValueError, match="Only public IP addresses"):
        transport.pin_url("https://example.com/", ("127.0.0.1",))
