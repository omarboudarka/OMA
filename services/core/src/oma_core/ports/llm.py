"""LLM: every model call goes through this port.

Callers name a task, not a model. The adapter maps the task to a model through
`config/model_policy.yaml`, so changing models never touches calling code.
"""

from collections.abc import Sequence
from typing import Literal, Protocol

from pydantic import BaseModel

from oma_core.domain.errors import OmaError


class UnknownTask(OmaError):
    """No model is configured for this task."""


class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class Usage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0


class Completion(BaseModel):
    text: str
    model: str
    usage: Usage = Usage()


class LLM(Protocol):
    async def complete(self, task: str, messages: Sequence[Message]) -> Completion:
        """Return the model's reply.

        Raises `UnknownTask` for a task with no model, and `ValueError` if `messages` is empty.
        """
        ...

    async def extract[T: BaseModel](
        self, task: str, messages: Sequence[Message], schema: type[T]
    ) -> T:
        """Return the model's reply parsed into `schema`. Raises as `complete` does."""
        ...
