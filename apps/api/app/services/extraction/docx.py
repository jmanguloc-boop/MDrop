import re
from pathlib import Path

from docx import Document as open_docx
from docx.document import Document as DocxDocument
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph

from app.domain.document_model import Block, DocumentMetaModel, IntermediateDocument
from app.services.extraction.base import Extractor

_HEADING_STYLE_RE = re.compile(r"heading\s*(\d+)", re.IGNORECASE)


class DocxExtractor(Extractor):
    """python-docx: walks paragraphs and tables in document order."""

    def extract(self, path: Path, filename: str) -> IntermediateDocument:
        document = open_docx(path)
        blocks = [block for item in _iter_block_items(document) for block in self._to_blocks(item)]
        return IntermediateDocument(
            blocks=blocks,
            source=DocumentMetaModel(
                filename=filename,
                format="docx",
                pages=None,
                size_bytes=path.stat().st_size,
            ),
        )

    def _to_blocks(self, item: Paragraph | Table) -> list[Block]:
        if isinstance(item, Table):
            rows = [[cell.text for cell in row.cells] for row in item.rows]
            return [Block(type="table", rows=rows)] if rows else []

        text = item.text.strip()
        if not text:
            return []

        style_name = item.style.name if item.style is not None else ""
        heading_match = _HEADING_STYLE_RE.search(style_name)
        if heading_match:
            return [Block(type="heading", text=text, level=int(heading_match.group(1)))]
        if style_name.lower() == "title":
            return [Block(type="heading", text=text, level=1)]
        if "list" in style_name.lower():
            return [Block(type="list", text=text)]
        return [Block(type="paragraph", text=text)]


def _iter_block_items(document: DocxDocument):
    for child in document.element.body.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, document)
        elif isinstance(child, CT_Tbl):
            yield Table(child, document)
