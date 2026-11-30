"""Vector index: embeddings of concepts and chunks, searched by similarity."""

from collections.abc import Mapping, Sequence
from typing import Protocol

from pydantic import BaseModel, JsonValue

from oma_core.domain.errors import OmaError


class DimensionMismatch(OmaError):
    """A vector's length differs from the index's dimension."""


class VectorItem(BaseModel):
    id: str
    vector: list[float]
    metadata: dict[str, JsonValue] = {}


class VectorHit(BaseModel):
    id: str
    score: float
    """Cosine similarity: higher is closer."""
    metadata: dict[str, JsonValue]


class VectorIndex(Protocol):
    @property
    def dimension(self) -> int: ...

    async def upsert(self, items: Sequence[VectorItem]) -> None:
        """Insert items, replacing any with the same ID. Raises `DimensionMismatch`."""
        ...

    async def query(
        self,
        vector: Sequence[float],
        *,
        k: int,
        where: Mapping[str, JsonValue] | None = None,
    ) -> list[VectorHit]:
        """Return up to `k` items, closest first, whose metadata equals every pair in `where`.

        Raises `DimensionMismatch`.
        """
        ...

    async def delete(self, ids: Sequence[str]) -> None:
        """Remove items by ID. Unknown IDs are ignored."""
        ...
