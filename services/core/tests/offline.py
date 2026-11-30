"""Blocks network access for unit tests. `tests/unit/conftest.py` applies it to every test."""

import socket
from typing import Any

import pytest


class NetworkAccessError(RuntimeError):
    """Raised when a unit test tries to reach the network."""


def _refuse(*args: Any, **kwargs: Any) -> Any:
    raise NetworkAccessError("unit tests run offline; use a fake adapter")


def block_network(monkeypatch: pytest.MonkeyPatch) -> None:
    """Refuse every non-Unix socket connection and every DNS lookup."""
    real_connect = socket.socket.connect
    real_connect_ex = socket.socket.connect_ex

    def connect(self: socket.socket, address: Any) -> None:
        if self.family != socket.AF_UNIX:
            _refuse()
        real_connect(self, address)

    def connect_ex(self: socket.socket, address: Any) -> int:
        if self.family != socket.AF_UNIX:
            _refuse()
        return real_connect_ex(self, address)

    monkeypatch.setattr(socket.socket, "connect", connect)
    monkeypatch.setattr(socket.socket, "connect_ex", connect_ex)
    monkeypatch.setattr(socket, "create_connection", _refuse)
    monkeypatch.setattr(socket, "getaddrinfo", _refuse)
