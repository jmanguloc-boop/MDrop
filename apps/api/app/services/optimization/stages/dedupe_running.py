from collections import Counter

from app.domain.document_model import Block, IntermediateDocument
from app.services.optimization.stages.base import Stage

_MAX_RUNNING_LEN = 80  # headers/footers are short; long repeats are real content
_MIN_REPEATS = 3  # must repeat across at least 3 blocks to look page-repeated


class DedupeRunningStage(Stage):
    """Drops repeated running headers/footers, keeping the first occurrence."""

    name = "dedupe_running"

    def apply(self, document: IntermediateDocument) -> IntermediateDocument:
        candidates = [
            block.text.strip()
            for block in document.blocks
            if block.text and len(block.text.strip()) <= _MAX_RUNNING_LEN
        ]
        counts = Counter(candidates)
        running = {text for text, n in counts.items() if n >= _MIN_REPEATS}

        seen: set[str] = set()
        kept: list[Block] = []
        for block in document.blocks:
            text = block.text.strip() if block.text else None
            if text is not None and text in running:
                if text in seen:
                    continue
                seen.add(text)
            kept.append(block)

        return IntermediateDocument(blocks=kept, source=document.source)
