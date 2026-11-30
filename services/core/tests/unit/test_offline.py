import socket

import pytest

from tests.unit.conftest import NetworkAccessError


def test_unit_tests_cannot_open_network_connections() -> None:
    with pytest.raises(NetworkAccessError):
        socket.create_connection(("example.com", 443), timeout=1)


def test_unit_tests_cannot_resolve_hostnames() -> None:
    with pytest.raises(NetworkAccessError):
        socket.getaddrinfo("example.com", 443)
