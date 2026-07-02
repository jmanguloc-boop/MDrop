from pathlib import Path

import fitz  # PyMuPDF
import pdfplumber

from app.domain.document_model import Block, DocumentMetaModel, IntermediateDocument
from app.services.extraction.base import Extractor

_HEADING_SIZE_RATIO = 1.15  # span font size vs page-median to qualify as a heading


class PdfExtractor(Extractor):
    """PyMuPDF for text layout (heading detection via relative font size),
    pdfplumber for tables. Faithful, not pixel-perfect.
    """

    def extract(self, path: Path, filename: str) -> IntermediateDocument:
        blocks: list[Block] = []
        with fitz.open(path) as fitz_doc, pdfplumber.open(path) as plumber_doc:
            page_count = fitz_doc.page_count
            for page_index in range(page_count):
                blocks.extend(self._extract_page_text(fitz_doc[page_index]))
                blocks.extend(self._extract_page_tables(plumber_doc.pages[page_index]))
                if page_index < page_count - 1:
                    blocks.append(Block(type="pagebreak"))

        return IntermediateDocument(
            blocks=blocks,
            source=DocumentMetaModel(
                filename=filename,
                format="pdf",
                pages=page_count,
                size_bytes=path.stat().st_size,
            ),
        )

    def _extract_page_text(self, page: fitz.Page) -> list[Block]:
        page_dict = page.get_text("dict")
        sizes = [
            span["size"]
            for block in page_dict["blocks"]
            if block.get("type") == 0
            for line in block["lines"]
            for span in line["spans"]
            if span["text"].strip()
        ]
        median_size = sorted(sizes)[len(sizes) // 2] if sizes else 0

        blocks: list[Block] = []
        for block in page_dict["blocks"]:
            if block.get("type") != 0:
                continue
            lines_text = []
            max_span_size = 0.0
            for line in block["lines"]:
                line_text = "".join(span["text"] for span in line["spans"]).strip()
                if not line_text:
                    continue
                lines_text.append(line_text)
                max_span_size = max(max_span_size, max((s["size"] for s in line["spans"]), default=0))
            text = "\n".join(lines_text).strip()
            if not text:
                continue
            if median_size and max_span_size >= median_size * _HEADING_SIZE_RATIO:
                blocks.append(Block(type="heading", text=text, level=1))
            else:
                blocks.append(Block(type="paragraph", text=text))
        return blocks

    def _extract_page_tables(self, page: pdfplumber.page.Page) -> list[Block]:
        blocks: list[Block] = []
        for table in page.extract_tables():
            rows = [[cell or "" for cell in row] for row in table if row]
            if rows:
                blocks.append(Block(type="table", rows=rows))
        return blocks
