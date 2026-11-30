import pytest

from oma_core.adapters.fakes.blob_storage import FakeBlobStorage
from oma_core.ports.blob_storage import BlobStorage
from tests.contracts.blob_storage_contract import BlobStorageContract


class TestFakeBlobStorage(BlobStorageContract):
    @pytest.fixture
    def storage(self) -> BlobStorage:
        return FakeBlobStorage()
