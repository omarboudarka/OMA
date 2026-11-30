import pytest

from oma_core.adapters.fakes.telemetry import FakeTelemetry, RecordedSpan
from oma_core.ports.telemetry import Telemetry
from tests.contracts.telemetry_contract import TelemetryContract


class TestFakeTelemetry(TelemetryContract):
    @pytest.fixture
    def telemetry(self) -> Telemetry:
        return FakeTelemetry()


def test_events_are_recorded_with_their_attributes() -> None:
    telemetry = FakeTelemetry()

    telemetry.event("upload.received", size=3)

    assert telemetry.events == [("upload.received", {"size": 3})]


def test_spans_are_recorded_with_their_outcome() -> None:
    telemetry = FakeTelemetry()

    with telemetry.span("stage.parse", document_id="d1"):
        pass
    with pytest.raises(RuntimeError), telemetry.span("stage.embed"):
        raise RuntimeError

    assert telemetry.spans == [
        RecordedSpan(name="stage.parse", attributes={"document_id": "d1"}, ok=True),
        RecordedSpan(name="stage.embed", attributes={}, ok=False),
    ]
