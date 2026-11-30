from oma_core.ports.document_parser import Page, ParsedDocument, UnsupportedMediaType

PAGE_BREAK = "\f"


class FakeDocumentParser:
    """Reads UTF-8 text and Markdown. A form feed (\\f) separates pages."""

    supported_media_types = frozenset({"text/plain", "text/markdown"})

    async def parse(self, content: bytes, media_type: str) -> ParsedDocument:
        if media_type not in self.supported_media_types:
            raise UnsupportedMediaType(media_type)
        chunks = content.decode("utf-8").split(PAGE_BREAK)
        return ParsedDocument(
            media_type=media_type,
            pages=[Page(number=n, text=text) for n, text in enumerate(chunks, start=1)],
        )
