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
        """Insert items, replacing any with the same ID. Raises `DimensionMismatch`.

        If one batch repeats an ID, the last item wins: adapters dedupe before writing.
        """
        ...

    async def query(
        self,
        vector: Sequence[float],
        *,
        k: int,
        where: Mapping[str, JsonValue] | None = None,
    ) -> list[VectorHit]:
        """Return up to `k` items, closest first, whose metadata equals every pair in `where`.

        `where` matches like JSONB containment: the key must exist and the value must have
        the same JSON type. Results are the exact top `k` after filtering, so an approximate
        index must not drop matches (for pgvector HNSW: iterative scans or an exact scan).
        Raises `ValueError` if `k < 1`, and `DimensionMismatch`.
        """
        ...

    async def delete(self, ids: Sequence[str]) -> None:
        """Remove items by ID. Unknown IDs are ignored."""
        ...
