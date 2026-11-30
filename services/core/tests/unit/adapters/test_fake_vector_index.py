import pytest
from pydantic import JsonValue

from oma_core.adapters.fakes.vector_index import FakeVectorIndex
from oma_core.ports.vector_index import VectorIndex, VectorItem
from tests.contracts.vector_index_contract import DIMENSION, VectorIndexContract


class TestFakeVectorIndex(VectorIndexContract):
    @pytest.fixture
    def index(self) -> VectorIndex:
        return FakeVectorIndex(dimension=DIMENSION)


async def test_a_zero_vector_scores_zero_instead_of_dividing_by_zero() -> None:
    index = FakeVectorIndex(dimension=2)
    await index.upsert([VectorItem(id="a", vector=[1.0, 0.0])])

    hits = await index.query([0.0, 0.0], k=1)

    assert hits[0].score == 0.0


@pytest.mark.parametrize(
    ("stored", "where"),
    [
        ({"x": True}, {"x": 1}),  # bool is not int, as in JSONB
        ({}, {"x": None}),  # a missing key does not match null
    ],
)
async def test_where_matches_like_jsonb_containment(
    stored: dict[str, JsonValue], where: dict[str, JsonValue]
) -> None:
    index = FakeVectorIndex(dimension=2)
    await index.upsert([VectorItem(id="a", vector=[1.0, 0.0], metadata=stored)])

    assert await index.query([1.0, 0.0], k=1, where=where) == []
