class FakeFeatureFlags:
    """In-memory flags: on for everyone, or on for chosen subjects."""

    def __init__(self) -> None:
        self._on_for_all: set[str] = set()
        self._on_for: dict[str, set[str]] = {}

    def enable(self, flag: str, *, subject: str | None = None) -> None:
        if subject is None:
            self._on_for_all.add(flag)
        else:
            self._on_for.setdefault(flag, set()).add(subject)

    def disable(self, flag: str) -> None:
        """Turn `flag` off for everyone, including subjects it was targeted at."""
        self._on_for_all.discard(flag)
        self._on_for.pop(flag, None)

    async def is_enabled(self, flag: str, *, subject: str | None = None) -> bool:
        if flag in self._on_for_all:
            return True
        return subject is not None and subject in self._on_for.get(flag, set())
