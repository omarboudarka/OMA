"""Behaviour every DocumentParser adapter must have.

Subclass and provide the `parser` fixture, plus a `sample` fixture: a two-page document in a
format the adapter supports whose second page contains `LATEX`, written exactly as here.
"""

import pytest

from oma_core.ports.document_parser import DocumentParser, UnsupportedMediaType

LATEX = r"\int_0^1 x^2 \, dx = \frac{1}{3}"


class DocumentParserContract:
    @pytest.fixture
    def parser(self) -> DocumentParser:
        raise NotImplementedError("subclasses provide the adapter under test")

    @pytest.fixture
    def sample(self) -> tuple[bytes, str]:
        raise NotImplementedError("subclasses provide (content, media_type)")

    async def test_pages_are_numbered_from_one(
        self, parser: DocumentParser, sample: tuple[bytes, str]
    ) -> None:
        content, media_type = sample

        parsed = await parser.parse(content, media_type)

        assert [page.number for page in parsed.pages] == [1, 2]
        assert parsed.media_type == media_type

    async def test_latex_survives_parsing_verbatim(
        self, parser: DocumentParser, sample: tuple[bytes, str]
    ) -> None:
        content, media_type = sample

        parsed = await parser.parse(content, media_type)

        assert LATEX in parsed.pages[1].text

    async def test_sample_media_type_is_declared_supported(
        self, parser: DocumentParser, sample: tuple[bytes, str]
    ) -> None:
        assert sample[1] in parser.supported_media_types

    async def test_unsupported_media_type_is_rejected(self, parser: DocumentParser) -> None:
        with pytest.raises(UnsupportedMediaType):
            await parser.parse(b"\x00", "application/x-oma-unsupported")
