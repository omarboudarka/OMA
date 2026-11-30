"""Composition root: the one place that picks an adapter for each port."""

from dataclasses import dataclass

from oma_core.adapters.fakes.auth import FakeAuthenticator
from oma_core.adapters.fakes.blob_storage import FakeBlobStorage
from oma_core.adapters.fakes.document_parser import FakeDocumentParser
from oma_core.adapters.fakes.feature_flags import FakeFeatureFlags
from oma_core.adapters.fakes.llm import FakeLLM
from oma_core.adapters.fakes.task_queue import FakeTaskQueue
from oma_core.adapters.fakes.telemetry import FakeTelemetry
from oma_core.adapters.fakes.vector_index import FakeVectorIndex
from oma_core.ports.auth import Authenticator
from oma_core.ports.blob_storage import BlobStorage
from oma_core.ports.document_parser import DocumentParser
from oma_core.ports.feature_flags import FeatureFlags
from oma_core.ports.llm import LLM
from oma_core.ports.task_queue import TaskQueue
from oma_core.ports.telemetry import Telemetry
from oma_core.ports.vector_index import VectorIndex

FAKE_EMBEDDING_DIMENSION = 8


@dataclass(frozen=True, slots=True)
class Container:
    llm: LLM
    parser: DocumentParser
    storage: BlobStorage
    queue: TaskQueue
    vectors: VectorIndex
    auth: Authenticator
    flags: FeatureFlags
    telemetry: Telemetry


def build_fake_container() -> Container:
    """Every port backed by its in-memory fake: the whole app runs offline."""
    return Container(
        llm=FakeLLM(),
        parser=FakeDocumentParser(),
        storage=FakeBlobStorage(),
        queue=FakeTaskQueue(),
        vectors=FakeVectorIndex(dimension=FAKE_EMBEDDING_DIMENSION),
        auth=FakeAuthenticator(),
        flags=FakeFeatureFlags(),
        telemetry=FakeTelemetry(),
    )
