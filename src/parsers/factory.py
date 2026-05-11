# src/parsers/factory.py
from .base import BaseParser
from .text_parser import TextParser
from .pdf_parser import PDFParser
from .image_parser import ImageParser

_PARSERS = {
    "txt": TextParser,
    "md": TextParser,
    "pdf": PDFParser,
    "png": ImageParser,
    "jpg": ImageParser,
    "jpeg": ImageParser,
}


def get_parser(file_type: str) -> BaseParser:
    parser_cls = _PARSERS.get(file_type.lower())
    if not parser_cls:
        raise ValueError(f"Unsupported file type: {file_type}")
    return parser_cls()
