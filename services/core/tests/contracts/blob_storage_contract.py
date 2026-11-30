"""Behaviour every BlobStorage adapter must have. Subclass and provide the `storage` fixture.

Each test writes under its own random key prefix, so the suite can run against a shared
bucket and survives leftovers from an earlier failed run.
"""

from uuid import uuid4

import pytest

from oma_core.domain.errors import NotFound
from oma_core.ports.blob_storage import Blob, BlobStorage


class BlobStorageContract:
    @pytest.fixture
    def storage(self) -> BlobStorage:
        raise NotImplementedError("subclasses provide the adapter under test")

    @pytest.fixture
    def prefix(self) -> str:
        return f"contract/{uuid4().hex}/"

    async def test_get_returns_what_put_stored(self, storage: BlobStorage, prefix: str) -> None:
        await storage.put(f"{prefix}a.pdf", b"%PDF-1.7", content_type="application/pdf")

        assert await storage.get(f"{prefix}a.pdf") == Blob(
            data=b"%PDF-1.7", content_type="application/pdf"
        )

    async def test_put_overwrites_an_existing_key(self, storage: BlobStorage, prefix: str) -> None:
        await storage.put(f"{prefix}k", b"old", content_type="text/plain")
        await storage.put(f"{prefix}k", b"new", content_type="text/markdown")

        assert await storage.get(f"{prefix}k") == Blob(data=b"new", content_type="text/markdown")

    async def test_get_of_a_missing_key_raises_not_found(
        self, storage: BlobStorage, prefix: str
    ) -> None:
        with pytest.raises(NotFound):
            await storage.get(f"{prefix}missing")

    async def test_exists_reflects_put_and_delete(self, storage: BlobStorage, prefix: str) -> None:
        assert not await storage.exists(f"{prefix}k")

        await storage.put(f"{prefix}k", b"x", content_type="text/plain")
        assert await storage.exists(f"{prefix}k")

        await storage.delete(f"{prefix}k")
        assert not await storage.exists(f"{prefix}k")

    async def test_delete_of_a_missing_key_is_a_no_op(
        self, storage: BlobStorage, prefix: str
    ) -> None:
        await storage.delete(f"{prefix}missing")
