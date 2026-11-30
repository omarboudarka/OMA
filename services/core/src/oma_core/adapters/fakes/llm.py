from collections.abc import Sequence

from pydantic import BaseModel, ValidationError

from oma_core.ports.llm import (
    Completion,
    EmptyConversation,
    ExtractionFailed,
    Message,
    UnknownTask,
)

FAKE_MODEL = "fake-llm"


class FakeLLM:
    """Replays scripted replies per task and records every call. Never touches the network."""

    def __init__(self) -> None:
        self._scripts: dict[str, list[str]] = {}
        self._served: dict[str, int] = {}
        self.calls: list[tuple[str, list[Message]]] = []

    def script(self, task: str, *replies: str) -> None:
        """Reply to `task` with `replies` in order, then keep repeating the last one."""
        if not replies:
            raise ValueError("script at least one reply")
        self._scripts[task] = list(replies)
        self._served[task] = 0

    async def complete(self, task: str, messages: Sequence[Message]) -> Completion:
        if not messages:
            raise EmptyConversation(task)
        if task not in self._scripts:
            raise UnknownTask(task)
        self.calls.append((task, list(messages)))
        replies = self._scripts[task]
        served = self._served[task]
        self._served[task] = served + 1
        return Completion(text=replies[min(served, len(replies) - 1)], model=FAKE_MODEL)

    async def extract[T: BaseModel](
        self, task: str, messages: Sequence[Message], schema: type[T]
    ) -> T:
        completion = await self.complete(task, messages)
        try:
            return schema.model_validate_json(completion.text)
        except ValidationError as error:
            raise ExtractionFailed(f"{task}: {error}") from error
