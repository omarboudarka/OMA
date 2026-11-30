"""Behaviour every VectorIndex adapter must have.

Subclass and provide the `index` fixture: an index of dimension `DIMENSION`. Each test tags
its items with a random `run`, filters on it, and deletes its items afterwards, so the suite
can share an index without leaving rows behind.
"""

from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from uuid import uuid4

import pytest

from oma_core.ports.vector_index import DimensionMismatch, VectorIndex, VectorItem

DIMENSION = 3


@dataclass
class Scope:
    """One test's items: IDs and a `run` tag unique to that test."""

    run: str = field(default_factory=lambda: uuid4().hex)
    created: list[str] = field(default_factory=list)

    def id(self, name: str) -> str:
        return f"{self.run}-{name}"

    def item(self, name: str, vector: list[float], **metadata: str) -> VectorItem:
        self.created.append(self.id(name))
        return VectorItem(id=self.id(name), vector=vector, metadata={"run": self.run, **metadata})

    @property
    def where(self) -> dict[str, str]:
        return {"run": self.run}


class VectorIndexContract:
    @pytest.fixture
    def index(self) -> VectorIndex:
        raise NotImplementedError("subclasses provide an adapter of dimension DIMENSION")

    @pytest.fixture
    async def scope(self, index: VectorIndex) -> AsyncIterator[Scope]:
        scope = Scope()
        yield scope
        await index.delete(scope.created)

    async def test_query_returns_nearest_first(self, index: VectorIndex, scope: Scope) -> None:
        await index.upsert(
            [
                scope.item("x", [1.0, 0.0, 0.0]),
                scope.item("y", [0.0, 1.0, 0.0]),
                scope.item("xy", [1.0, 1.0, 0.0]),
            ]
        )

        hits = await index.query([1.0, 0.1, 0.0], k=3, where=scope.where)

        assert [hit.id for hit in hits] == [scope.id("x"), scope.id("xy"), scope.id("y")]
        assert hits[0].score > hits[1].score > hits[2].score

    async def test_query_returns_at_most_k_hits(self, index: VectorIndex, scope: Scope) -> None:
        await index.upsert([scope.item(str(n), [1.0, float(n), 0.0]) for n in range(5)])

        hits = await index.query([1.0, 0.0, 0.0], k=2, where=scope.where)

        assert len(hits) == 2

    async def test_k_below_one_is_rejected(self, index: VectorIndex) -> None:
        with pytest.raises(ValueError):
            await index.query([1.0, 0.0, 0.0], k=0)

    async def test_where_filters_on_metadata(self, index: VectorIndex, scope: Scope) -> None:
        await index.upsert(
            [
                scope.item("en", [1.0, 0.0, 0.0], lang="en"),
                scope.item("fr", [1.0, 0.0, 0.0], lang="fr"),
            ]
        )

        hits = await index.query([1.0, 0.0, 0.0], k=5, where={**scope.where, "lang": "fr"})

        assert [hit.id for hit in hits] == [scope.id("fr")]
        assert hits[0].metadata["lang"] == "fr"

    async def test_upsert_replaces_an_item_with_the_same_id(
        self, index: VectorIndex, scope: Scope
    ) -> None:
        await index.upsert([scope.item("a", [1.0, 0.0, 0.0], version="1")])
        await index.upsert([scope.item("a", [0.0, 1.0, 0.0], version="2")])

        hits = await index.query([0.0, 1.0, 0.0], k=5, where=scope.where)

        assert [(hit.id, hit.metadata["version"]) for hit in hits] == [(scope.id("a"), "2")]

    async def test_deleted_items_are_not_returned(self, index: VectorIndex, scope: Scope) -> None:
        await index.upsert([scope.item("a", [1.0, 0.0, 0.0])])

        await index.delete([scope.id("a"), scope.id("never-existed")])

        assert await index.query([1.0, 0.0, 0.0], k=5, where=scope.where) == []

    async def test_vectors_of_the_wrong_dimension_are_rejected(
        self, index: VectorIndex, scope: Scope
    ) -> None:
        assert index.dimension == DIMENSION
        with pytest.raises(DimensionMismatch):
            await index.upsert([scope.item("a", [1.0, 0.0])])
        with pytest.raises(DimensionMismatch):
            await index.query([1.0, 0.0], k=1)
