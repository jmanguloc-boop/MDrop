from pathlib import Path

from pptx import Presentation

from app.domain.document_model import Block, DocumentMetaModel, IntermediateDocument
from app.services.extraction.base import Extractor


class PptxExtractor(Extractor):
    """python-pptx: heading per slide, paragraph per text shape, table block
    per table shape.
    """

    def extract(self, path: Path, filename: str) -> IntermediateDocument:
        presentation = Presentation(str(path))
        blocks: list[Block] = []

        for slide_index, slide in enumerate(presentation.slides, start=1):
            blocks.append(Block(type="heading", text=f"Slide {slide_index}", level=2))
            title_shape = slide.shapes.title
            for shape in slide.shapes:
                if shape.has_table:
                    rows = [[cell.text for cell in row.cells] for row in shape.table.rows]
                    if rows:
                        blocks.append(Block(type="table", rows=rows))
                elif shape.has_text_frame:
                    text = shape.text_frame.text.strip()
                    if not text:
                        continue
                    is_title = title_shape is not None and shape.shape_id == title_shape.shape_id
                    blocks.append(
                        Block(
                            type="heading" if is_title else "paragraph",
                            text=text,
                            level=3 if is_title else None,
                        )
                    )

        return IntermediateDocument(
            blocks=blocks,
            source=DocumentMetaModel(
                filename=filename,
                format="pptx",
                pages=len(presentation.slides),
                size_bytes=path.stat().st_size,
            ),
        )
