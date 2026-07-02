import re

from app.domain.document_model import IntermediateDocument
from app.services.optimization.stages.base import Stage

_DECORATIVE_LINE = re.compile(r"^[\s\-=_*~]{3,}$")


class FormattingNoiseStage(Stage):
    """Drops decorative rules/separator lines and style-only metadata that
    the renderer would never surface anyway.
    """

    name = "formatting_noise"

    def apply(self, document: IntermediateDocument) -> IntermediateDocument:
        kept = []
        for block in document.blocks:
            if block.type == "rule":
                continue
            if block.text and _DECORATIVE_LINE.match(block.text.strip()):
                continue
            if block.meta:
                block = block.model_copy(update={"meta": {}})
            kept.append(block)
        return IntermediateDocument(blocks=kept, source=document.source)
