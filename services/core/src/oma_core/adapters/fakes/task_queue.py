from collections.abc import Mapping

from pydantic import JsonValue

from oma_core.domain.errors import NotFound
from oma_core.ports.task_queue import Job, JobStatus


class FakeTaskQueue:
    """In-memory TaskQueue. Jobs are recorded, never run; tests move them with `set_status`."""

    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}
        self._latest_by_key: dict[str, str] = {}

    @property
    def jobs(self) -> list[Job]:
        """Every job queued so far, in enqueue order."""
        return list(self._jobs.values())

    async def enqueue(
        self, task: str, payload: Mapping[str, JsonValue], *, idempotency_key: str
    ) -> str:
        latest = self._latest_by_key.get(idempotency_key)
        if latest is not None and self._jobs[latest].status != "failed":
            return latest
        job_id = f"job-{len(self._jobs) + 1}"
        self._jobs[job_id] = Job(
            id=job_id,
            task=task,
            payload=dict(payload),
            idempotency_key=idempotency_key,
            status="queued",
        )
        self._latest_by_key[idempotency_key] = job_id
        return job_id

    async def get(self, job_id: str) -> Job:
        try:
            return self._jobs[job_id]
        except KeyError:
            raise NotFound(job_id) from None

    def set_status(self, job_id: str, status: JobStatus) -> None:
        """Move a job to `status`, as a worker would."""
        self._jobs[job_id] = self._jobs[job_id].model_copy(update={"status": status})
