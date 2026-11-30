"""Telemetry: events and timed spans.

Synchronous on purpose: recording is fire-and-forget, tracing APIs such as OpenTelemetry are
synchronous, and an `await` on every log line would add nothing.

Adapters must never block the caller: buffer records in memory and export them in the
background (for OpenTelemetry, a `BatchSpanProcessor`), never make a network call inside
`event` or `span`. They must never raise from telemetry calls, and spans must let the
caller's exceptions through unchanged.
"""

from contextlib import AbstractContextManager
from typing import Protocol

type AttributeValue = str | int | float | bool


class Telemetry(Protocol):
    # `name` is positional-only so that an attribute may also be called `name`.
    def event(self, name: str, /, **attributes: AttributeValue) -> None: ...

    def span(self, name: str, /, **attributes: AttributeValue) -> AbstractContextManager[None]:
        """Time the `with` block under `name`, marking it failed if the block raises."""
        ...
