import pytest

from oma_core.adapters.fakes.document_parser import FakeDocumentParser
from oma_core.ports.document_parser import DocumentParser
from tests.contracts.document_parser_contract import (
    LATEX,
    DocumentParserContract,
    normalise_latex,
)


class TestFakeDocumentParser(DocumentParserContract):
    @pytest.fixture
    def parser(self) -> DocumentParser:
        return FakeDocumentParser()

    @pytest.fixture
    def sample(self) -> tuple[bytes, str]:
        text = f"# Integrals\n\fWe compute ${LATEX}$."
        return text.encode(), "text/markdown"


def test_normalise_latex_ignores_spacing_and_brace_differences() -> None:
    assert normalise_latex(r"\int_{0}^{1} x^{2}\,dx=\frac{1}{3}") == normalise_latex(LATEX)


def test_normalise_latex_still_tells_different_formulas_apart() -> None:
    assert normalise_latex(r"\int_0^1 x^3 \, dx") != normalise_latex(r"\int_0^1 x^2 \, dx")
