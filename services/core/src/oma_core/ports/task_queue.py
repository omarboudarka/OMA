"""Task queue: background jobs for pipeline stages."""

from collections.abc import Mapping
from typing import Protocol

from pydantic import BaseModel, JsonValue


class Job(BaseModel):
    id: str
    task: str
    payload: dict[str, JsonValue]
    idempotency_key: str


class TaskQueue(Protocol):
    async def enqueue(
        self, task: str, payload: Mapping[str, JsonValue], *, idempotency_key: str
    ) -> str:
        """Queue `task` and return its job ID.

        Enqueueing again with the same `idempotency_key` returns the existing job's ID and
        queues nothing. Pipeline stages use `document_id:stage:pipeline_version` as the key.
        """
        ...

    async def get(self, job_id: str) -> Job:
        """Return the job. Raises `NotFound` if there is none."""
        ...
