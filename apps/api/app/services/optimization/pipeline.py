from collections.abc import Iterator

from app.domain.document_model import IntermediateDocument
from app.schemas.progress import StageEvent
from app.services.optimization.stages.base import Stage


class OptimizationPipeline:
    """Runs an ordered list of stages, emitting a StageEvent per stage.

    All sub-stages are surfaced to the UI under the coarse "optimizing" phase
    (see ARCHITECTURE.md §3.3's Extracting/Reconstructing/Optimizing/Generating
    Markdown progress screen); the stage name goes in the event message.
    """

    def __init__(self, stages: list[Stage]) -> None:
        self._stages = stages

    def run(
        self, document: IntermediateDocument
    ) -> Iterator[tuple[IntermediateDocument, StageEvent]]:
        total = len(self._stages)
        for index, stage in enumerate(self._stages, start=1):
            document = stage.apply(document)
            percent = round(index / total * 100) if total else 100
            yield document, StageEvent(
                stage="optimizing",
                status="done",
                percent=percent,
                message=stage.name,
            )
