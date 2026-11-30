from oma_core.domain.errors import NotFound
from oma_core.ports.blob_storage import Blob


class FakeBlobStorage:
    """In-memory BlobStorage."""

    def __init__(self) -> None:
        self._blobs: dict[str, Blob] = {}

    async def put(self, key: str, data: bytes, *, content_type: str) -> None:
        self._blobs[key] = Blob(data=data, content_type=content_type)

    async def get(self, key: str) -> Blob:
        try:
            return self._blobs[key]
        except KeyError:
            raise NotFound(key) from None

    async def exists(self, key: str) -> bool:
        return key in self._blobs

    async def delete(self, key: str) -> None:
        self._blobs.pop(key, None)
