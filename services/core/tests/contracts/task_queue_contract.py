"""Behaviour every TaskQueue adapter must have.

Subclass and provide the `queue` fixture, and implement `fail_job`, which marks a job as
failed the way a worker would. Each test uses its own random idempotency keys, so the suite
can run against a shared database.
"""

from uuid import uuid4

import pytest

from oma_core.domain.errors import NotFound
from oma_core.ports.task_queue import TaskQueue


class TaskQueueContract:
    @pytest.fixture
    def queue(self) -> TaskQueue:
        raise NotImplementedError("subclasses provide the adapter under test")

    @pytest.fixture
    def key(self) -> str:
        return f"contract-{uuid4().hex}:parse:1"

    async def fail_job(self, queue: TaskQueue, job_id: str) -> None:
        raise NotImplementedError("subclasses mark the job as failed")

    async def test_enqueued_job_can_be_read_back(self, queue: TaskQueue, key: str) -> None:
        job_id = await queue.enqueue("parse", {"document_id": "d1"}, idempotency_key=key)

        job = await queue.get(job_id)

        assert job.id == job_id
        assert job.task == "parse"
        assert job.payload == {"document_id": "d1"}
        assert job.idempotency_key == key
        assert job.status == "queued"

    async def test_same_idempotency_key_returns_the_same_job(
        self, queue: TaskQueue, key: str
    ) -> None:
        first = await queue.enqueue("parse", {"document_id": "d1"}, idempotency_key=key)
        second = await queue.enqueue("parse", {"document_id": "d1"}, idempotency_key=key)

        assert first == second

    async def test_different_idempotency_keys_create_different_jobs(
        self, queue: TaskQueue, key: str
    ) -> None:
        first = await queue.enqueue("parse", {"document_id": "d1"}, idempotency_key=key)
        second = await queue.enqueue("parse", {"document_id": "d1"}, idempotency_key=key + "x")

        assert first != second

    async def test_a_failed_job_can_be_queued_again(self, queue: TaskQueue, key: str) -> None:
        first = await queue.enqueue("parse", {"document_id": "d1"}, idempotency_key=key)
        await self.fail_job(queue, first)

        retry = await queue.enqueue("parse", {"document_id": "d1"}, idempotency_key=key)

        assert retry != first
        assert (await queue.get(first)).status == "failed"
        assert (await queue.get(retry)).status == "queued"

    async def test_get_of_an_unknown_job_raises_not_found(self, queue: TaskQueue) -> None:
        with pytest.raises(NotFound):
            await queue.get(f"no-such-job-{uuid4().hex}")
