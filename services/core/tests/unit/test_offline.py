import socket

import pytest

from tests.offline import NetworkAccessError


def test_unit_tests_cannot_open_network_connections() -> None:
    with pytest.raises(NetworkAccessError):
        socket.create_connection(("example.com", 443), timeout=1)


def test_unit_tests_cannot_resolve_hostnames() -> None:
    with pytest.raises(NetworkAccessError):
        socket.getaddrinfo("example.com", 443)


def test_connect_ex_is_blocked_for_internet_sockets() -> None:
    with (
        socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock,
        pytest.raises(NetworkAccessError),
    ):
        sock.connect_ex(("127.0.0.1", 9))
