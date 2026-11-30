"""Unit tests run offline: any attempt to open a network connection fails the test."""

import pytest

from tests.offline import block_network


@pytest.fixture(autouse=True)
def _no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    block_network(monkeypatch)
