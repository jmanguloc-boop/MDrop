from pathlib import Path

from app.domain.document_model import Block, DocumentMetaModel, IntermediateDocument
from app.services.extraction.base import Extractor


class TextExtractor(Extractor):
    """Plain text / Markdown passthrough: one block per blank-line-separated
    paragraph. No structure to infer beyond that.
    """

    def extract(self, path: Path, filename: str) -> IntermediateDocument:
        raw = path.read_text(encoding="utf-8", errors="replace")
        paragraphs = [p.strip() for p in raw.split("\n\n")]
        blocks = [Block(type="paragraph", text=p) for p in paragraphs if p]
        return IntermediateDocument(
            blocks=blocks,
            source=DocumentMetaModel(
                filename=filename,
                format=Path(filename).suffix.lstrip(".").lower() or "txt",
                pages=None,
                size_bytes=path.stat().st_size,
            ),
        )
