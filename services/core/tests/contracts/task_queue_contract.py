"""Behaviour every TaskQueue adapter must have. Subclass and provide the `queue` fixture."""

import pytest

from oma_core.domain.errors import NotFound
from oma_core.ports.task_queue import TaskQueue


class TaskQueueContract:
    @pytest.fixture
    def queue(self) -> TaskQueue:
        raise NotImplementedError("subclasses provide the adapter under test")

    async def test_enqueued_job_can_be_read_back(self, queue: TaskQueue) -> None:
        job_id = await queue.enqueue("parse", {"document_id": "d1"}, idempotency_key="d1:parse:1")

        job = await queue.get(job_id)

        assert job.id == job_id
        assert job.task == "parse"
        assert job.payload == {"document_id": "d1"}
        assert job.idempotency_key == "d1:parse:1"

    async def test_same_idempotency_key_returns_the_same_job(self, queue: TaskQueue) -> None:
        first = await queue.enqueue("parse", {"document_id": "d1"}, idempotency_key="d1:parse:1")
        second = await queue.enqueue("parse", {"document_id": "d1"}, idempotency_key="d1:parse:1")

        assert first == second

    async def test_different_idempotency_keys_create_different_jobs(self, queue: TaskQueue) -> None:
        first = await queue.enqueue("parse", {"document_id": "d1"}, idempotency_key="d1:parse:1")
        second = await queue.enqueue("parse", {"document_id": "d1"}, idempotency_key="d1:parse:2")

        assert first != second

    async def test_get_of_an_unknown_job_raises_not_found(self, queue: TaskQueue) -> None:
        with pytest.raises(NotFound):
            await queue.get("no-such-job")
