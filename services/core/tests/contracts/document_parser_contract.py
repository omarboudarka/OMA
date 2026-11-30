"""Behaviour every DocumentParser adapter must have.

Subclass and provide the `parser` fixture, plus a `sample` fixture: a two-page document in a
format the adapter supports whose second page contains the formula in `LATEX`
(the integral of x^2 from 0 to 1 equals 1/3). A parser that reads LaTeX source must keep it
as written; one that reads PDFs emits its own LaTeX, so the check ignores spacing and braces.
"""

import re

import pytest

from oma_core.ports.document_parser import DocumentParser, UnsupportedMediaType

LATEX = r"\int_0^1 x^2 \, dx = \frac{1}{3}"

_LATEX_NOISE = re.compile(r"\s|[{}]|\\[,;:!]")


def normalise_latex(text: str) -> str:
    """Drop whitespace, braces and LaTeX spacing commands, which vary between parsers."""
    return _LATEX_NOISE.sub("", text)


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

    async def test_math_comes_out_as_latex(
        self, parser: DocumentParser, sample: tuple[bytes, str]
    ) -> None:
        content, media_type = sample

        parsed = await parser.parse(content, media_type)

        assert normalise_latex(LATEX) in normalise_latex(parsed.pages[1].text)

    async def test_sample_media_type_is_declared_supported(
        self, parser: DocumentParser, sample: tuple[bytes, str]
    ) -> None:
        assert sample[1] in parser.supported_media_types

    async def test_unsupported_media_type_is_rejected(self, parser: DocumentParser) -> None:
        with pytest.raises(UnsupportedMediaType):
            await parser.parse(b"\x00", "application/x-oma-unsupported")
