# src/parsers/base.py
from dataclasses import dataclass, field
from typing import Any
from abc import ABC, abstractmethod


@dataclass
class ParsedChunk:
    content: str
    content_type: str  # "text", "table", "image_description"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ParsedDocument:
    filename: str
    file_type: str
    chunks: list[ParsedChunk]
    metadata: dict[str, Any] = field(default_factory=dict)


class BaseParser(ABC):
    @abstractmethod
    async def parse(self, file_path: str) -> ParsedDocument:
        pass
