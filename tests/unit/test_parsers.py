# tests/unit/test_parsers.py
import pytest
from pathlib import Path
from src.parsers.base import ParsedDocument, ParsedChunk
from src.parsers.text_parser import TextParser
from src.parsers.factory import get_parser


def test_parsed_chunk_creation():
    chunk = ParsedChunk(content="Hello world", content_type="text", metadata={"page": 1})
    assert chunk.content == "Hello world"
    assert chunk.content_type == "text"
    assert chunk.metadata == {"page": 1}


def test_parsed_document_creation():
    chunks = [
        ParsedChunk(content="Chunk 1", content_type="text", metadata={}),
        ParsedChunk(content="Chunk 2", content_type="text", metadata={}),
    ]
    doc = ParsedDocument(
        filename="test.txt",
        file_type="text",
        chunks=chunks,
        metadata={"total_pages": 1}
    )
    assert doc.filename == "test.txt"
    assert len(doc.chunks) == 2


@pytest.mark.asyncio
async def test_text_parser(tmp_path):
    test_file = tmp_path / "test.txt"
    test_file.write_text("Hello World\n\nThis is a test document.")

    parser = TextParser()
    result = await parser.parse(str(test_file))

    assert isinstance(result, ParsedDocument)
    assert result.filename == "test.txt"
    assert result.file_type == "text"
    assert len(result.chunks) > 0
    assert "Hello World" in result.chunks[0].content


@pytest.mark.asyncio
async def test_text_parser_empty_file(tmp_path):
    test_file = tmp_path / "empty.txt"
    test_file.write_text("")

    parser = TextParser()
    result = await parser.parse(str(test_file))

    assert isinstance(result, ParsedDocument)
    assert len(result.chunks) == 0


def test_factory_get_text_parser():
    parser = get_parser("txt")
    assert isinstance(parser, TextParser)


def test_factory_get_md_parser():
    parser = get_parser("md")
    assert isinstance(parser, TextParser)


def test_factory_get_unknown_parser():
    with pytest.raises(ValueError, match="Unsupported file type"):
        get_parser("xyz")
