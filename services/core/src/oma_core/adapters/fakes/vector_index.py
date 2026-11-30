import math
from collections.abc import Mapping, Sequence

from pydantic import JsonValue

from oma_core.ports.vector_index import DimensionMismatch, VectorHit, VectorItem


class FakeVectorIndex:
    """In-memory VectorIndex: brute-force cosine similarity over every item."""

    def __init__(self, dimension: int) -> None:
        self._dimension = dimension
        self._items: dict[str, VectorItem] = {}

    @property
    def dimension(self) -> int:
        return self._dimension

    async def upsert(self, items: Sequence[VectorItem]) -> None:
        for item in items:
            self._check(item.vector)
        for item in items:
            self._items[item.id] = item

    async def query(
        self,
        vector: Sequence[float],
        *,
        k: int,
        where: Mapping[str, JsonValue] | None = None,
    ) -> list[VectorHit]:
        self._check(vector)
        conditions = dict(where or {})
        hits = [
            VectorHit(id=item.id, score=_cosine(vector, item.vector), metadata=item.metadata)
            for item in self._items.values()
            if all(item.metadata.get(key) == value for key, value in conditions.items())
        ]
        hits.sort(key=lambda hit: hit.score, reverse=True)
        return hits[:k]

    async def delete(self, ids: Sequence[str]) -> None:
        for id_ in ids:
            self._items.pop(id_, None)

    def _check(self, vector: Sequence[float]) -> None:
        if len(vector) != self._dimension:
            raise DimensionMismatch(f"expected {self._dimension} values, got {len(vector)}")


def _cosine(a: Sequence[float], b: Sequence[float]) -> float:
    norms = math.hypot(*a) * math.hypot(*b)
    if norms == 0:
        return 0.0
    return sum(x * y for x, y in zip(a, b, strict=True)) / norms
