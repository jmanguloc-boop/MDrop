import re

from app.domain.document_model import IntermediateDocument
from app.services.optimization.stages.base import Stage

_TRAILING_SPACES = re.compile(r"[ \t]+\n")
_MULTI_BLANK_LINES = re.compile(r"\n{3,}")
_TEXT_BEARING_TYPES = {"heading", "paragraph", "quote", "list", "code"}


class WhitespaceStage(Stage):
    """Trims blocks and collapses runs of blank lines; drops now-empty
    text-bearing blocks.
    """

    name = "whitespace"

    def apply(self, document: IntermediateDocument) -> IntermediateDocument:
        kept = []
        for block in document.blocks:
            if block.text is None:
                kept.append(block)
                continue
            text = _TRAILING_SPACES.sub("\n", block.text)
            text = _MULTI_BLANK_LINES.sub("\n\n", text).strip()
            if not text and block.type in _TEXT_BEARING_TYPES:
                continue
            kept.append(block.model_copy(update={"text": text}))
        return IntermediateDocument(blocks=kept, source=document.source)
