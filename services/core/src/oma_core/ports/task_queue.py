"""Task queue: background jobs for pipeline stages."""

from collections.abc import Mapping
from typing import Literal, Protocol

from pydantic import BaseModel, JsonValue

JobStatus = Literal["queued", "running", "succeeded", "failed"]


class Job(BaseModel):
    id: str
    task: str
    payload: dict[str, JsonValue]
    idempotency_key: str
    status: JobStatus


class TaskQueue(Protocol):
    async def enqueue(
        self, task: str, payload: Mapping[str, JsonValue], *, idempotency_key: str
    ) -> str:
        """Queue `task` and return its job ID.

        Pipeline stages use `document_id:stage:pipeline_version` as the key. If the latest
        job with this key is queued, running or succeeded, return its ID and queue nothing.
        If it failed, queue a new job, so a failed stage can be retried without bumping the
        pipeline version.

        Adapters keep their own key-to-job mapping to do this: Procrastinate's
        `queueing_lock` only covers queued jobs and raises instead of returning an ID.
        """
        ...

    async def get(self, job_id: str) -> Job:
        """Return the job. Raises `NotFound` if there is none."""
        ...
