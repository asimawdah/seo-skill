import socket

import pytest

import seoskill.safety as safety_module

from seoskill.safety import UnsafeURLError, validate_url, validate_url_and_resolve


def test_accepts_public_ip_and_removes_fragment() -> None:
    assert validate_url("https://8.8.8.8/path#section") == "https://8.8.8.8/path"


@pytest.mark.parametrize(
    "url",
    [
        "file:///etc/passwd",
        "ftp://example.com/file",
        "http://localhost/admin",
        "http://127.0.0.1/",
        "http://10.0.0.1/",
        "http://[::1]/",
        "http://user:password@example.com/",
        "",
    ],
)
def test_rejects_unsafe_urls(url: str) -> None:
    with pytest.raises(UnsafeURLError):
        validate_url(url)


def test_returns_exact_public_addresses_for_transport_pinning(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_getaddrinfo(*args: object, **kwargs: object) -> list[tuple[object, ...]]:
        return [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("8.8.8.8", 443)),
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("8.8.8.8", 443)),
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("8.8.4.4", 443)),
        ]

    monkeypatch.setattr(socket, "getaddrinfo", fake_getaddrinfo)
    normalized, addresses = validate_url_and_resolve("https://example.test/path#section")
    assert normalized == "https://example.test/path"
    assert addresses == ("8.8.8.8", "8.8.4.4")


def test_rejects_hostname_with_mixed_public_and_private_dns(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_getaddrinfo(*args: object, **kwargs: object) -> list[tuple[object, ...]]:
        return [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("8.8.8.8", 443)),
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.168.1.9", 443)),
        ]

    monkeypatch.setattr(socket, "getaddrinfo", fake_getaddrinfo)
    with pytest.raises(UnsafeURLError, match="non-public"):
        validate_url("https://rebinding.example/")
