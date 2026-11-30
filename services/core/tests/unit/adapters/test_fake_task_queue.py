import pytest

from oma_core.adapters.fakes.task_queue import FakeTaskQueue
from oma_core.ports.task_queue import TaskQueue
from tests.contracts.task_queue_contract import TaskQueueContract


class TestFakeTaskQueue(TaskQueueContract):
    @pytest.fixture
    def queue(self) -> TaskQueue:
        return FakeTaskQueue()

    async def fail_job(self, queue: TaskQueue, job_id: str) -> None:
        assert isinstance(queue, FakeTaskQueue)
        queue.set_status(job_id, "failed")


async def test_fake_lists_jobs_in_enqueue_order() -> None:
    queue = FakeTaskQueue()
    await queue.enqueue("parse", {}, idempotency_key="a")
    await queue.enqueue("embed", {}, idempotency_key="b")

    assert [job.task for job in queue.jobs] == ["parse", "embed"]
