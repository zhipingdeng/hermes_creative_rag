# src/parsers/text_parser.py
from pathlib import Path
from .base import BaseParser, ParsedDocument, ParsedChunk


class TextParser(BaseParser):
    async def parse(self, file_path: str) -> ParsedDocument:
        path = Path(file_path)
        content = path.read_text(encoding="utf-8")

        # Split by double newlines for paragraphs
        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]

        chunks = []
        for i, para in enumerate(paragraphs):
            chunks.append(ParsedChunk(
                content=para,
                content_type="text",
                metadata={"chunk_index": i}
            ))

        return ParsedDocument(
            filename=path.name,
            file_type="text",
            chunks=chunks,
            metadata={"total_chunks": len(chunks)}
        )
