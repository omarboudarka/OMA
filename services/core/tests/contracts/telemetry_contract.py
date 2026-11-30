"""Behaviour every Telemetry adapter must have. Subclass and provide the `telemetry` fixture.

What a backend receives can't be checked in a vendor-neutral way, so the suite checks that
telemetry never gets in the caller's way: it accepts every attribute type, nests, and lets
exceptions through unchanged.
"""

import pytest

from oma_core.ports.telemetry import Telemetry


class Boom(Exception):
    pass


class TelemetryContract:
    @pytest.fixture
    def telemetry(self) -> Telemetry:
        raise NotImplementedError("subclasses provide the adapter under test")

    def test_events_accept_every_attribute_type(self, telemetry: Telemetry) -> None:
        telemetry.event("contract.event", text="a", count=1, ratio=0.5, flag=True)

    def test_spans_nest(self, telemetry: Telemetry) -> None:
        with telemetry.span("contract.outer", stage="parse"), telemetry.span("contract.inner"):
            telemetry.event("contract.inside")

    def test_an_exception_inside_a_span_propagates_unchanged(self, telemetry: Telemetry) -> None:
        error = Boom("stage failed")

        with pytest.raises(Boom) as raised, telemetry.span("contract.failing"):
            raise error

        assert raised.value is error
