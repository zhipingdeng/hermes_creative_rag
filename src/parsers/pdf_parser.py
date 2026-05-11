# src/parsers/pdf_parser.py
from pathlib import Path
from .base import BaseParser, ParsedDocument, ParsedChunk


class PDFParser(BaseParser):
    async def parse(self, file_path: str) -> ParsedDocument:
        import pdfplumber

        path = Path(file_path)
        chunks = []

        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                # Extract text
                text = page.extract_text()
                if text:
                    chunks.append(ParsedChunk(
                        content=text,
                        content_type="text",
                        metadata={"page": page_num + 1}
                    ))

                # Extract tables
                tables = page.extract_tables()
                for table_idx, table in enumerate(tables):
                    table_text = "\n".join(
                        ["\t".join([str(cell) if cell else "" for cell in row]) for row in table]
                    )
                    chunks.append(ParsedChunk(
                        content=table_text,
                        content_type="table",
                        metadata={"page": page_num + 1, "table_index": table_idx}
                    ))

        return ParsedDocument(
            filename=path.name,
            file_type="pdf",
            chunks=chunks,
            metadata={"total_pages": len(pdf.pages) if 'pdf' in locals() else 0}
        )
