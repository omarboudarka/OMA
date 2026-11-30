"""Composition root: the one place that picks an adapter for each port."""

from dataclasses import dataclass

from oma_core.adapters.fakes.blob_storage import FakeBlobStorage
from oma_core.adapters.fakes.document_parser import FakeDocumentParser
from oma_core.adapters.fakes.llm import FakeLLM
from oma_core.adapters.fakes.task_queue import FakeTaskQueue
from oma_core.ports.blob_storage import BlobStorage
from oma_core.ports.document_parser import DocumentParser
from oma_core.ports.llm import LLM
from oma_core.ports.task_queue import TaskQueue


@dataclass(frozen=True, slots=True)
class Container:
    llm: LLM
    parser: DocumentParser
    storage: BlobStorage
    queue: TaskQueue


def build_fake_container() -> Container:
    """Every port backed by its in-memory fake: the whole app runs offline."""
    return Container(
        llm=FakeLLM(),
        parser=FakeDocumentParser(),
        storage=FakeBlobStorage(),
        queue=FakeTaskQueue(),
    )
