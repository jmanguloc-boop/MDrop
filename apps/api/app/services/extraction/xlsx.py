from pathlib import Path

import openpyxl

from app.domain.document_model import Block, DocumentMetaModel, IntermediateDocument
from app.services.extraction.base import Extractor


class XlsxExtractor(Extractor):
    """openpyxl: one heading + one table block per non-empty sheet."""

    def extract(self, path: Path, filename: str) -> IntermediateDocument:
        workbook = openpyxl.load_workbook(path, data_only=True, read_only=True)
        blocks: list[Block] = []
        for sheet in workbook.worksheets:
            rows = [
                [("" if cell is None else str(cell)) for cell in row]
                for row in sheet.iter_rows(values_only=True)
                if any(cell is not None for cell in row)
            ]
            if not rows:
                continue
            blocks.append(Block(type="heading", text=sheet.title, level=2))
            blocks.append(Block(type="table", rows=rows))
        sheet_count = len(workbook.worksheets)
        workbook.close()

        return IntermediateDocument(
            blocks=blocks,
            source=DocumentMetaModel(
                filename=filename,
                format="xlsx",
                pages=sheet_count,
                size_bytes=path.stat().st_size,
            ),
        )
