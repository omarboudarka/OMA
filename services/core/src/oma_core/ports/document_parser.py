"""Document parser: turns an uploaded file into page text, keeping math as LaTeX."""

from typing import Protocol

from pydantic import BaseModel

from oma_core.domain.errors import OmaError


class UnsupportedMediaType(OmaError):
    """The parser cannot read this media type."""


class Page(BaseModel):
    number: int
    """1-based, in document order."""
    text: str
    """Page text. Math is LaTeX: kept as written when the source is LaTeX or Markdown,
    and converted to LaTeX when the source is a PDF or a scan."""


class ParsedDocument(BaseModel):
    media_type: str
    pages: list[Page]


class DocumentParser(Protocol):
    @property
    def supported_media_types(self) -> frozenset[str]: ...

    async def parse(self, content: bytes, media_type: str) -> ParsedDocument:
        """Parse `content`. Raises `UnsupportedMediaType` for a type it cannot read."""
        ...
