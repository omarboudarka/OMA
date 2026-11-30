import pytest

from oma_core.adapters.fakes.document_parser import FakeDocumentParser
from oma_core.ports.document_parser import DocumentParser
from tests.contracts.document_parser_contract import LATEX, DocumentParserContract


class TestFakeDocumentParser(DocumentParserContract):
    @pytest.fixture
    def parser(self) -> DocumentParser:
        return FakeDocumentParser()

    @pytest.fixture
    def sample(self) -> tuple[bytes, str]:
        text = f"# Integrals\n\fWe compute ${LATEX}$."
        return text.encode(), "text/markdown"
