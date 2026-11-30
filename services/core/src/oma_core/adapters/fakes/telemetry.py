from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from oma_core.ports.telemetry import AttributeValue


@dataclass(frozen=True, slots=True)
class RecordedSpan:
    name: str
    attributes: dict[str, AttributeValue]
    ok: bool


class FakeTelemetry:
    """Records events and finished spans in memory, for tests to inspect."""

    def __init__(self) -> None:
        self.events: list[tuple[str, dict[str, AttributeValue]]] = []
        self.spans: list[RecordedSpan] = []

    def event(self, name: str, /, **attributes: AttributeValue) -> None:
        self.events.append((name, attributes))

    @contextmanager
    def span(self, name: str, /, **attributes: AttributeValue) -> Iterator[None]:
        try:
            yield
        except BaseException:
            self.spans.append(RecordedSpan(name=name, attributes=attributes, ok=False))
            raise
        self.spans.append(RecordedSpan(name=name, attributes=attributes, ok=True))
