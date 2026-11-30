"""Behaviour every VectorIndex adapter must have.

Subclass and provide the `index` fixture: an index of dimension `DIMENSION`. Each test tags
its items with a random `run` and filters on it, so the suite can share an index.
"""

from uuid import uuid4

import pytest

from oma_core.ports.vector_index import DimensionMismatch, VectorIndex, VectorItem

DIMENSION = 3


class VectorIndexContract:
    @pytest.fixture
    def index(self) -> VectorIndex:
        raise NotImplementedError("subclasses provide an adapter of dimension DIMENSION")

    @pytest.fixture
    def run(self) -> str:
        return uuid4().hex

    @staticmethod
    def item(run: str, id_: str, vector: list[float], **metadata: str) -> VectorItem:
        return VectorItem(id=f"{run}-{id_}", vector=vector, metadata={"run": run, **metadata})

    async def test_query_returns_nearest_first(self, index: VectorIndex, run: str) -> None:
        await index.upsert(
            [
                self.item(run, "x", [1.0, 0.0, 0.0]),
                self.item(run, "y", [0.0, 1.0, 0.0]),
                self.item(run, "xy", [1.0, 1.0, 0.0]),
            ]
        )

        hits = await index.query([1.0, 0.1, 0.0], k=3, where={"run": run})

        assert [hit.id for hit in hits] == [f"{run}-x", f"{run}-xy", f"{run}-y"]
        assert hits[0].score > hits[1].score > hits[2].score

    async def test_query_returns_at_most_k_hits(self, index: VectorIndex, run: str) -> None:
        await index.upsert([self.item(run, str(n), [1.0, float(n), 0.0]) for n in range(5)])

        hits = await index.query([1.0, 0.0, 0.0], k=2, where={"run": run})

        assert len(hits) == 2

    async def test_where_filters_on_metadata(self, index: VectorIndex, run: str) -> None:
        await index.upsert(
            [
                self.item(run, "en", [1.0, 0.0, 0.0], lang="en"),
                self.item(run, "fr", [1.0, 0.0, 0.0], lang="fr"),
            ]
        )

        hits = await index.query([1.0, 0.0, 0.0], k=5, where={"run": run, "lang": "fr"})

        assert [hit.id for hit in hits] == [f"{run}-fr"]
        assert hits[0].metadata["lang"] == "fr"

    async def test_upsert_replaces_an_item_with_the_same_id(
        self, index: VectorIndex, run: str
    ) -> None:
        await index.upsert([self.item(run, "a", [1.0, 0.0, 0.0], version="1")])
        await index.upsert([self.item(run, "a", [0.0, 1.0, 0.0], version="2")])

        hits = await index.query([0.0, 1.0, 0.0], k=5, where={"run": run})

        assert [(hit.id, hit.metadata["version"]) for hit in hits] == [(f"{run}-a", "2")]

    async def test_deleted_items_are_not_returned(self, index: VectorIndex, run: str) -> None:
        await index.upsert([self.item(run, "a", [1.0, 0.0, 0.0])])

        await index.delete([f"{run}-a", f"{run}-never-existed"])

        assert await index.query([1.0, 0.0, 0.0], k=5, where={"run": run}) == []

    async def test_vectors_of_the_wrong_dimension_are_rejected(
        self, index: VectorIndex, run: str
    ) -> None:
        assert index.dimension == DIMENSION
        with pytest.raises(DimensionMismatch):
            await index.upsert([self.item(run, "a", [1.0, 0.0])])
        with pytest.raises(DimensionMismatch):
            await index.query([1.0, 0.0], k=1)
