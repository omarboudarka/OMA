"""Behaviour every LLM adapter must have.

Subclass and provide the `llm` fixture, from recorded fixtures for real adapters. It must
answer `SMOKE_TASK` with any non-empty text, `EXTRACT_TASK` with JSON matching `Definition`,
and `BAD_EXTRACT_TASK` with something that does not match `Definition`. It must not know
`UNKNOWN_TASK`.
"""

import pytest
from pydantic import BaseModel

from oma_core.ports.llm import LLM, EmptyConversation, ExtractionFailed, Message, UnknownTask

SMOKE_TASK = "contract.smoke"
EXTRACT_TASK = "contract.extract"
BAD_EXTRACT_TASK = "contract.bad-extract"
UNKNOWN_TASK = "contract.no-such-task"

PROMPT = [Message(role="user", content="Define a limit of a sequence.")]


class Definition(BaseModel):
    term: str
    statement: str


class LLMContract:
    @pytest.fixture
    def llm(self) -> LLM:
        raise NotImplementedError("subclasses provide the adapter under test")

    async def test_complete_returns_text_and_the_model_used(self, llm: LLM) -> None:
        completion = await llm.complete(SMOKE_TASK, PROMPT)

        assert completion.text
        assert completion.model

    async def test_extract_returns_an_instance_of_the_schema(self, llm: LLM) -> None:
        result = await llm.extract(EXTRACT_TASK, PROMPT, Definition)

        assert isinstance(result, Definition)

    async def test_extract_raises_when_the_reply_does_not_fit_the_schema(self, llm: LLM) -> None:
        with pytest.raises(ExtractionFailed):
            await llm.extract(BAD_EXTRACT_TASK, PROMPT, Definition)

    async def test_unknown_task_is_rejected(self, llm: LLM) -> None:
        with pytest.raises(UnknownTask):
            await llm.complete(UNKNOWN_TASK, PROMPT)

    async def test_empty_conversation_is_rejected(self, llm: LLM) -> None:
        with pytest.raises(EmptyConversation):
            await llm.complete(SMOKE_TASK, [])
