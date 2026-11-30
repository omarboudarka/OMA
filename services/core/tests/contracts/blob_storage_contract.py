"""Behaviour every BlobStorage adapter must have. Subclass and provide the `storage` fixture."""

import pytest

from oma_core.domain.errors import NotFound
from oma_core.ports.blob_storage import Blob, BlobStorage


class BlobStorageContract:
    @pytest.fixture
    def storage(self) -> BlobStorage:
        raise NotImplementedError("subclasses provide the adapter under test")

    async def test_get_returns_what_put_stored(self, storage: BlobStorage) -> None:
        await storage.put("docs/a.pdf", b"%PDF-1.7", content_type="application/pdf")

        assert await storage.get("docs/a.pdf") == Blob(
            data=b"%PDF-1.7", content_type="application/pdf"
        )

    async def test_put_overwrites_an_existing_key(self, storage: BlobStorage) -> None:
        await storage.put("k", b"old", content_type="text/plain")
        await storage.put("k", b"new", content_type="text/markdown")

        assert await storage.get("k") == Blob(data=b"new", content_type="text/markdown")

    async def test_get_of_a_missing_key_raises_not_found(self, storage: BlobStorage) -> None:
        with pytest.raises(NotFound):
            await storage.get("missing")

    async def test_exists_reflects_put_and_delete(self, storage: BlobStorage) -> None:
        assert not await storage.exists("k")

        await storage.put("k", b"x", content_type="text/plain")
        assert await storage.exists("k")

        await storage.delete("k")
        assert not await storage.exists("k")

    async def test_delete_of_a_missing_key_is_a_no_op(self, storage: BlobStorage) -> None:
        await storage.delete("missing")
