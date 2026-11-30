"""Feature flags: turn behaviour on for everyone or for chosen users."""

from typing import Protocol


class FeatureFlags(Protocol):
    async def is_enabled(self, flag: str, *, subject: str | None = None) -> bool:
        """Whether `flag` is on, for `subject` (a user ID) if given.

        An unknown flag is off, so a missing flag never turns on unfinished behaviour. For
        the same reason adapters fail closed: if the flag backend is down or slow, return
        False rather than raise.
        """
        ...
