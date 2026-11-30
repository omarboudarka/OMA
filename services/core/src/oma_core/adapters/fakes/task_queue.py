from collections.abc import Mapping

from pydantic import JsonValue

from oma_core.domain.errors import NotFound
from oma_core.ports.task_queue import Job


class FakeTaskQueue:
    """In-memory TaskQueue. Jobs are recorded, never run."""

    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}
        self._by_key: dict[str, str] = {}

    @property
    def jobs(self) -> list[Job]:
        """Every job queued so far, in enqueue order."""
        return list(self._jobs.values())

    async def enqueue(
        self, task: str, payload: Mapping[str, JsonValue], *, idempotency_key: str
    ) -> str:
        if idempotency_key in self._by_key:
            return self._by_key[idempotency_key]
        job_id = f"job-{len(self._jobs) + 1}"
        self._jobs[job_id] = Job(
            id=job_id, task=task, payload=dict(payload), idempotency_key=idempotency_key
        )
        self._by_key[idempotency_key] = job_id
        return job_id

    async def get(self, job_id: str) -> Job:
        try:
            return self._jobs[job_id]
        except KeyError:
            raise NotFound(job_id) from None
