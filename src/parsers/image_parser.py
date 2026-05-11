# src/parsers/image_parser.py
from pathlib import Path
from .base import BaseParser, ParsedDocument, ParsedChunk


class ImageParser(BaseParser):
    async def parse(self, file_path: str) -> ParsedDocument:
        from PIL import Image
        import pytesseract

        path = Path(file_path)
        image = Image.open(file_path)

        # OCR text extraction
        text = pytesseract.image_to_string(image, lang="chi_sim+eng")

        chunks = []
        if text.strip():
            chunks.append(ParsedChunk(
                content=text.strip(),
                content_type="text",
                metadata={"source": "ocr", "image_size": list(image.size)}
            ))

        # Image description
        chunks.append(ParsedChunk(
            content=f"Image: {path.name}, Size: {image.size}, Mode: {image.mode}",
            content_type="image_description",
            metadata={"filename": path.name, "size": image.size}
        ))

        return ParsedDocument(
            filename=path.name,
            file_type="image",
            chunks=chunks,
            metadata={"image_size": list(image.size)}
        )
