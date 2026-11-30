import pytest

from oma_core.adapters.fakes.llm import FakeLLM
from oma_core.ports.llm import LLM, Message
from tests.contracts.llm_contract import (
    BAD_EXTRACT_TASK,
    EXTRACT_TASK,
    PROMPT,
    SMOKE_TASK,
    LLMContract,
)


class TestFakeLLM(LLMContract):
    @pytest.fixture
    def llm(self) -> LLM:
        fake = FakeLLM()
        fake.script(SMOKE_TASK, "A sequence converges to L if ...")
        fake.script(EXTRACT_TASK, '{"term": "limit", "statement": "for every eps > 0 ..."}')
        fake.script(BAD_EXTRACT_TASK, "Sure! Here is the definition you asked for.")
        return fake


async def test_fake_records_every_call() -> None:
    fake = FakeLLM()
    fake.script("t", "ok")

    await fake.complete("t", PROMPT)

    assert fake.calls == [("t", PROMPT)]


async def test_fake_replays_scripted_responses_in_order_then_repeats_the_last() -> None:
    fake = FakeLLM()
    fake.script("t", "first", "second")
    prompt = [Message(role="user", content="hi")]

    texts = [(await fake.complete("t", prompt)).text for _ in range(3)]

    assert texts == ["first", "second", "second"]
