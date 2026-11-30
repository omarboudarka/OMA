"""Blob storage: raw uploaded files by key."""

from typing import Protocol

from pydantic import BaseModel


class Blob(BaseModel):
    data: bytes
    content_type: str


class BlobStorage(Protocol):
    async def put(self, key: str, data: bytes, *, content_type: str) -> None:
        """Store `data` under `key`, replacing anything already there."""
        ...

    async def get(self, key: str) -> Blob:
        """Return the blob at `key`. Raises `NotFound` if there is none."""
        ...

    async def exists(self, key: str) -> bool: ...

    async def delete(self, key: str) -> None:
        """Remove the blob at `key`. Deleting a missing key is not an error."""
        ...
